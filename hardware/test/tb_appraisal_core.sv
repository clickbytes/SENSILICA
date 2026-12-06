// Replays vectors (changed delta_out mac_used fault rst per line) through appraisal_core and prints the outputs per step.
module tb;
    logic clk = 0, rst = 1, fault = 0;
    logic [9:0] c = 0, d = 0, m = 0;
    wire [1:0] s_cap, s_thr, s_ref, f_cap, f_thr, f_ref;
    appraisal_core dut(.clk(clk), .rst(rst), .changed(c), .delta_out(d), .mac_used(m), .fault(fault),
        .s_cap(s_cap), .s_thr(s_thr), .s_ref(s_ref), .f_cap(f_cap), .f_thr(f_thr), .f_ref(f_ref));
    integer fd, r, a, b, e, f, g;
    initial begin
        fd = $fopen("vectors.txt", "r");
        @(negedge clk); @(negedge clk); rst = 0;
        while (!$feof(fd)) begin
            r = $fscanf(fd, "%d %d %d %d\n", a, b, e, f);
            if (r == 4) begin
                c = a; d = b; m = e; fault = f[0];
                #1 $display("%0d %0d %0d %0d %0d %0d", s_cap, s_thr, s_ref, f_cap, f_thr, f_ref);
                @(negedge clk);
            end
        end
        $finish;
    end
    always #5 clk = ~clk;
endmodule
