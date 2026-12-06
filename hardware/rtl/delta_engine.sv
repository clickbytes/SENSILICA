// Update array of an incremental linear operator: for every accepted input change (column j, delta d) all M lanes
// add W[k][j] * d to their accumulators in one cycle. The change detector and the choice of threshold and refresh
// live outside this block (here, in the test bench); this block is only the arithmetic and state.
// Weights are int8, delta is int18 (difference of two int16 inputs, widened), accumulators are int32.
module delta_engine #(
    parameter int M = 32,
    parameter int N = 64
) (
    input  logic                         clk,
    input  logic                         rst,        // synchronous: clears the accumulators
    // weight load port (one weight per cycle)
    input  logic                         w_we,
    input  logic [$clog2(M)-1:0]         w_row,
    input  logic [$clog2(N)-1:0]         w_col,
    input  logic signed [7:0]            w_data,
    // update port: one column of M products per cycle
    input  logic                         upd_valid,
    input  logic [$clog2(N)-1:0]         upd_col,
    input  logic signed [17:0]           upd_delta,
    output logic signed [M-1:0][31:0] y
);
    logic signed [7:0] w [0:M-1][0:N-1];

    always_ff @(posedge clk) begin
        if (w_we) w[w_row][w_col] <= w_data;
        if (rst) begin
            for (int k = 0; k < M; k++) y[k] <= '0;
        end else if (upd_valid) begin
            for (int k = 0; k < M; k++) y[k] <= y[k] + 32'(w[k][upd_col]) * 32'(upd_delta);
        end
    end
endmodule
