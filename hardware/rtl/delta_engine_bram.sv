// Delta update array with block-RAM weights (I-0026, Q-0008 memory part). One update per cycle: a (column, delta) pair reads one
// column of M signed WB-bit weights from a memory and adds weight x delta into M accumulators of AW bits. Widths follow C-0044 (int4
// weights, 18 to 21 bit accumulators; AW = 24 leaves a margin). Weights are the integer indices of the int4 matrix (the earlier
// tables' weights divided by 8), so outputs are 1/8 of those tables'. The change detector, the thresholds and the refresh policy are
// outside this block, as in delta_engine.sv. A column is written through a staging register in CH-bit chunks and committed to an
// address; a result lane is read through `rd_lane`, so that the pin count stays small. Latency: an update shows in y_out two cycles later.
module delta_engine_bram #(
    parameter int M  = 64,
    parameter int N  = 1024,
    parameter int WB = 4,
    parameter int DW = 10,
    parameter int AW = 24,
    parameter int CH = 16
) (
    input  logic                              clk,
    input  logic                              rst,          // synchronous: clears the accumulators
    // weight load: write a chunk of the staging register, then commit the register to a column
    input  logic                              ld_chunk_we,
    input  logic [$clog2(M*WB/CH)-1:0]        ld_chunk_idx,
    input  logic [CH-1:0]                     ld_chunk,
    input  logic                              ld_commit,
    input  logic [$clog2(N)-1:0]              ld_col,
    // update
    input  logic                              upd_valid,
    input  logic [$clog2(N)-1:0]              upd_col,
    input  logic signed [DW-1:0]              upd_delta,
    // result
    input  logic [$clog2(M)-1:0]              rd_lane,
    output logic signed [AW-1:0]              y_out
);
    logic [M*WB-1:0] stage;
    logic [M*WB-1:0] mem [0:N-1];
    logic [M*WB-1:0] rdata;
    logic            v0;
    logic signed [DW-1:0] d0;
    logic signed [M-1:0][AW-1:0] acc;

    always_ff @(posedge clk) begin
        if (ld_chunk_we) stage[ld_chunk_idx*CH +: CH] <= ld_chunk;
        if (ld_commit)   mem[ld_col] <= stage;
        rdata <= mem[upd_col];
        v0 <= upd_valid;
        d0 <= upd_delta;
    end

    always_ff @(posedge clk) begin
        for (int k = 0; k < M; k++) begin
            if (rst) acc[k] <= '0;
            else if (v0) acc[k] <= acc[k] + (($signed(rdata[k*WB +: WB])) * d0);
        end
    end

    assign y_out = acc[rd_lane];
endmodule
