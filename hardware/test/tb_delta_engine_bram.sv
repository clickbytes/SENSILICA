// Replays "op a b" lines through delta_engine_bram: L col hexword | U col delta | I cycles | R 0 0 (prints every lane) | Z (reset).
module tb;
    parameter int M = 64, N = 1024;
    localparam int CH = 16, NCH = M * 4 / CH;
    logic clk = 0, rst = 1;
    logic ld_chunk_we = 0, ld_commit = 0, upd_valid = 0;
    logic [$clog2(NCH)-1:0] ld_chunk_idx = 0;
    logic [CH-1:0] ld_chunk = 0;
    logic [$clog2(N)-1:0] ld_col = 0, upd_col = 0;
    logic signed [9:0] upd_delta = 0;
    logic [$clog2(M)-1:0] rd_lane = 0;
    wire signed [23:0] y_out;
    delta_engine_bram #(.M(M), .N(N)) dut(.*);
    integer fd, r, a, b, i, n;
    reg [8*8-1:0] op;
    reg [8*(M+8)-1:0] tok;
    reg [M*4-1:0] word;
    always #5 clk = ~clk;
    initial begin
        fd = $fopen("vectors.txt", "r");
        repeat (2) @(negedge clk);
        rst = 0;
        while (!$feof(fd)) begin
            r = $fscanf(fd, "%s %d %s\n", op, a, tok);
            if (r == 3) begin
                if (op[7:0] == "L") begin
                    r = $sscanf(tok, "%h", word);
                    for (i = 0; i < NCH; i = i + 1) begin
                        ld_chunk_we = 1; ld_chunk_idx = i; ld_chunk = word[i*CH +: CH]; @(negedge clk);
                    end
                    ld_chunk_we = 0; ld_commit = 1; ld_col = a; @(negedge clk); ld_commit = 0;
                end else if (op[7:0] == "U") begin
                    r = $sscanf(tok, "%d", b);
                    upd_valid = 1; upd_col = a; upd_delta = b; @(negedge clk); upd_valid = 0;
                end else if (op[7:0] == "I") begin
                    repeat (a) @(negedge clk);
                end else if (op[7:0] == "Z") begin
                    rst = 1; @(negedge clk); rst = 0;
                end else if (op[7:0] == "R") begin
                    for (i = 0; i < M; i = i + 1) begin
                        rd_lane = i; #1 $display("Y %0d %0d", i, y_out);
                    end
                    @(negedge clk);   // realign to the clock edge after the (M time units) read-out
                end
            end
        end
        $finish;
    end
endmodule
