// Appraisal core of D-0008 as RTL, reset state of D-0010 (I-0020, Q-0023). Bit-for-bit the reference analysis/appraisal_core_ref.py with two groups:
// `safety` (pinned) and `frame` (floor 0). Three bounded integer states U, N, E (0..256); the outputs are a function of the next
// state and the current inputs, so they equal the reference's return value of the same step. The core has no path to the
// supervisor or to any actuator: its only outputs are the three settings of each group (D-0006, D-0008).
module appraisal_core (
    input  logic        clk,
    input  logic        rst,          // synchronous
    input  logic [9:0]  changed,      // unsigned inputs, clamped to 0..256 here
    input  logic [9:0]  delta_out,
    input  logic [9:0]  mac_used,
    input  logic        fault,        // read-only flag from the supervisor
    output logic [1:0]  s_cap,        // safety group
    output logic [1:0]  s_thr,        // threshold minus one: 0 means 1, 1 means 2
    output logic [1:0]  s_ref,        // refresh code: 0, 1, 2 for 32, 64, 128
    output logic [1:0]  f_cap,        // frame group (non-safety, floor 0)
    output logic [1:0]  f_thr,
    output logic [1:0]  f_ref
);
    function automatic logic [8:0] clamp9(input logic [9:0] v);
        clamp9 = (v > 10'd256) ? 9'd256 : v[8:0];
    endfunction

    logic [8:0] U, N, E;
    wire signed [10:0] cu = {2'b00, clamp9(delta_out)};
    wire signed [10:0] cn = {2'b00, clamp9(changed)};
    wire signed [10:0] ce = {2'b00, clamp9(mac_used)};
    wire signed [10:0] su = {2'b00, U}, sn = {2'b00, N}, se = {2'b00, E};
    wire signed [10:0] nu_s = su + ((cu - su) >>> 2);      // arithmetic shift: floor, as Python's //
    wire signed [10:0] nn_s = sn + ((cn - sn) >>> 2);
    wire signed [10:0] ne_s = se + ((ce - se) >>> 2);
    wire [8:0] nu = nu_s[8:0], nn = nn_s[8:0], ne = ne_s[8:0];

    wire [9:0] sum = {1'b0, nu} + {1'b0, nn};
    wire [2:0] w0  = sum[9:7];                                   // (U + N) // 128, at most 4
    wire [1:0] w1  = (w0 > 3'd3) ? 2'd3 : w0[1:0];
    wire [1:0] w2  = (ne > 9'd192 && !fault && w1 != 2'd0) ? w1 - 2'd1 : w1;
    wire [1:0] want = fault ? 2'd3 : w2;

    always_ff @(posedge clk) begin
        if (rst) begin U <= 9'd256; N <= 9'd256; E <= '0; end   // start at maximum demand: the finest setting (D-0010)
        else begin U <= nu; N <= nn; E <= ne; end
    end

    assign s_cap = 2'd3; assign s_thr = 2'd0; assign s_ref = 2'd0;
    assign f_cap = want;
    assign f_thr = (want >= 2'd2) ? 2'd0 : 2'd1;
    assign f_ref = (fault || want == 2'd3) ? 2'd0 : (want != 2'd0) ? 2'd1 : 2'd2;

`ifdef FORMAL
    logic past_valid = 1'b0;
    always_ff @(posedge clk) past_valid <= 1'b1;
    always_comb if (!past_valid) assume (rst);
    always_ff @(posedge clk) if (past_valid) begin
        // P-A: the safety group is at its finest setting in every cycle
        assert (s_cap == 2'd3 && s_thr == 2'd0 && s_ref == 2'd0);
        // P-B: while the supervisor's fault flag is high, the frame group is at the finest cap and the quickest refresh
        if (fault) assert (f_cap == 2'd3 && f_ref == 2'd0 && f_thr == 2'd0);
        // P-C: every output is in its set
        assert (f_cap <= 2'd3 && f_thr <= 2'd1 && f_ref <= 2'd2);
        // P-E: the cycle after a reset is at the finest setting (D-0010)
        if ($past(rst)) assert (f_cap == 2'd3 && f_thr == 2'd0 && f_ref == 2'd0);
        // P-D: the states stay bounded
        assert (U <= 9'd256 && N <= 9'd256 && E <= 9'd256);
    end
`endif
endmodule
