// Independent actuation supervisor, first cut (T-0005, C-0008, D-0006). It knows nothing about perception, learning
// or the compute architecture: it sees only a numeric request and a heartbeat, and it is small enough to be checked
// exhaustively. A request is an untrusted proposal; this block decides what, if anything, reaches the actuator.
//
//   * a request whose magnitude exceeds LIMIT is never passed on, and latches the safe state;
//   * HB_TIMEOUT cycles without a heartbeat latch the safe state;
//   * the safe state outputs SAFE_VALUE (zero here; whether zero is a safe state is application-specific, SAFETY.md 3);
//   * it is left only after `restart` has been held for RESTART_GOOD consecutive cycles in which a heartbeat arrived
//     and no request was over the limit.
module safety_supervisor #(
    parameter int W            = 16,
    parameter int LIMIT        = 1000,
    parameter int HB_TIMEOUT   = 8,
    parameter int RESTART_GOOD = 4
) (
    input  logic                 clk,
    input  logic                 rst,         // synchronous; enters the safe state
    input  logic                 req_valid,
    input  logic signed [W-1:0]  req,
    input  logic                 heartbeat,
    input  logic                 restart,
    output logic signed [W-1:0]  cmd_out,
    output logic                 safe
);
    localparam logic signed [W-1:0] SAFE_VALUE = '0;
    localparam logic signed [W-1:0] LIM  = LIMIT;     // signed on purpose: a size cast W'(LIMIT) is unsigned and
    localparam logic signed [W-1:0] NLIM = -LIMIT;    // would turn every comparison below into an unsigned one
    localparam int CW = $clog2(HB_TIMEOUT + 2);
    localparam int RW = $clog2(RESTART_GOOD + 2);

    logic [CW-1:0] hb_age;
    logic [RW-1:0] good;

    wire over   = req_valid && ((req > LIM) || (req < NLIM));
    wire hb_bad = (hb_age >= CW'(HB_TIMEOUT)) && !heartbeat;

    always_ff @(posedge clk) begin
        if (rst) begin
            safe <= 1'b1; cmd_out <= SAFE_VALUE; hb_age <= CW'(HB_TIMEOUT); good <= '0;
        end else begin
            hb_age <= heartbeat ? '0 : (hb_age >= CW'(HB_TIMEOUT) ? hb_age : hb_age + 1'b1);
            if (over || hb_bad) begin
                safe <= 1'b1; good <= '0; cmd_out <= SAFE_VALUE;
            end else if (safe) begin
                cmd_out <= SAFE_VALUE;
                if (restart && heartbeat) begin
                    if (good + 1'b1 >= RW'(RESTART_GOOD)) begin safe <= 1'b0; good <= '0; end
                    else good <= good + 1'b1;
                end else good <= '0;
            end else begin
                cmd_out <= req_valid ? req : SAFE_VALUE;
            end
        end
    end

`ifdef FORMAL
    logic past_valid = 1'b0;
    always_ff @(posedge clk) past_valid <= 1'b1;
    always_comb if (!past_valid) assume (rst);
    int f_quiet = 0;                       // cycles since the last heartbeat, as the specification counts them
    always_ff @(posedge clk) f_quiet <= rst ? HB_TIMEOUT : heartbeat ? 0 : (f_quiet >= HB_TIMEOUT ? f_quiet : f_quiet + 1);
    always_ff @(posedge clk) if (past_valid) begin
        // P1: whatever was requested, the output magnitude never exceeds LIMIT
        assert (cmd_out <= LIM && cmd_out >= NLIM);
        // P2: in the safe state the output is the safe value
        if (safe) assert (cmd_out == SAFE_VALUE);
        // P3: an over-limit request enters the safe state and is not passed on
        if ($past(!rst) && $past(over)) assert (safe && cmd_out == SAFE_VALUE);
        // P4: HB_TIMEOUT cycles without a heartbeat enter the safe state. Stated against a separate counter
        //     that is written from the specification, not copied from the implementation.
        if ($past(!rst) && $past(f_quiet >= HB_TIMEOUT) && !$past(heartbeat)) assert (safe && cmd_out == SAFE_VALUE);
        // P5: the safe state is never left without a restart request
        if ($past(!rst) && $past(safe) && $past(!restart)) assert (safe);
        // P6: nor on the first cycle of a restart (RESTART_GOOD > 1 cycles are needed)
        if ($past(!rst) && $past(safe) && !$past(good) && RESTART_GOOD > 1) assert (safe);
    end
`endif
endmodule
