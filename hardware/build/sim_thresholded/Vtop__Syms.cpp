// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Symbol table implementation internals

#include "Vtop__pch.h"
#include "Vtop.h"
#include "Vtop___024root.h"

// FUNCTIONS
Vtop__Syms::~Vtop__Syms()
{

    // Tear down scope hierarchy
    __Vhier.remove(0, &__Vscope_delta_engine);
    __Vhier.remove(&__Vscope_delta_engine, &__Vscope_delta_engine__unnamedblk1);
    __Vhier.remove(&__Vscope_delta_engine, &__Vscope_delta_engine__unnamedblk2);

}

Vtop__Syms::Vtop__Syms(VerilatedContext* contextp, const char* namep, Vtop* modelp)
    : VerilatedSyms{contextp}
    // Setup internal state of the Syms class
    , __Vm_modelp{modelp}
    // Setup module instances
    , TOP{this, namep}
{
        // Check resources
        Verilated::stackCheck(289);
    // Configure time unit / time precision
    _vm_contextp__->timeunit(-12);
    _vm_contextp__->timeprecision(-12);
    // Setup each module's pointers to their submodules
    // Setup each module's pointer back to symbol table (for public functions)
    TOP.__Vconfigure(true);
    // Setup scopes
    __Vscope_TOP.configure(this, name(), "TOP", "TOP", "<null>", 0, VerilatedScope::SCOPE_OTHER);
    __Vscope_delta_engine.configure(this, name(), "delta_engine", "delta_engine", "delta_engine", -12, VerilatedScope::SCOPE_MODULE);
    __Vscope_delta_engine__unnamedblk1.configure(this, name(), "delta_engine.unnamedblk1", "unnamedblk1", "<null>", -12, VerilatedScope::SCOPE_OTHER);
    __Vscope_delta_engine__unnamedblk2.configure(this, name(), "delta_engine.unnamedblk2", "unnamedblk2", "<null>", -12, VerilatedScope::SCOPE_OTHER);

    // Set up scope hierarchy
    __Vhier.add(0, &__Vscope_delta_engine);
    __Vhier.add(&__Vscope_delta_engine, &__Vscope_delta_engine__unnamedblk1);
    __Vhier.add(&__Vscope_delta_engine, &__Vscope_delta_engine__unnamedblk2);

    // Setup export functions
    for (int __Vfinal = 0; __Vfinal < 2; ++__Vfinal) {
        __Vscope_TOP.varInsert(__Vfinal,"clk", &(TOP.clk), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,0);
        __Vscope_TOP.varInsert(__Vfinal,"rst", &(TOP.rst), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,0);
        __Vscope_TOP.varInsert(__Vfinal,"upd_col", &(TOP.upd_col), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,1 ,5,0);
        __Vscope_TOP.varInsert(__Vfinal,"upd_delta", &(TOP.upd_delta), false, VLVT_UINT32,VLVD_IN|VLVF_PUB_RW,1 ,17,0);
        __Vscope_TOP.varInsert(__Vfinal,"upd_valid", &(TOP.upd_valid), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,0);
        __Vscope_TOP.varInsert(__Vfinal,"w_col", &(TOP.w_col), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,1 ,5,0);
        __Vscope_TOP.varInsert(__Vfinal,"w_data", &(TOP.w_data), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,1 ,7,0);
        __Vscope_TOP.varInsert(__Vfinal,"w_row", &(TOP.w_row), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,1 ,4,0);
        __Vscope_TOP.varInsert(__Vfinal,"w_we", &(TOP.w_we), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,0);
        __Vscope_TOP.varInsert(__Vfinal,"y", &(TOP.y), false, VLVT_WDATA,VLVD_OUT|VLVF_PUB_RW,1, 1023,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"M", const_cast<void*>(static_cast<const void*>(&(TOP.delta_engine__DOT__M))), true, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY,1 ,31,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"N", const_cast<void*>(static_cast<const void*>(&(TOP.delta_engine__DOT__N))), true, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY,1 ,31,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"clk", &(TOP.delta_engine__DOT__clk), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"rst", &(TOP.delta_engine__DOT__rst), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"upd_col", &(TOP.delta_engine__DOT__upd_col), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,1 ,5,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"upd_delta", &(TOP.delta_engine__DOT__upd_delta), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,17,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"upd_valid", &(TOP.delta_engine__DOT__upd_valid), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        //UNSUP __Vscope_delta_engine.varInsert(__Vfinal,"w", &(TOP.delta_engine__DOT__w), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,3 ,7,0 ,0,31 ,0,63);
        __Vscope_delta_engine.varInsert(__Vfinal,"w_col", &(TOP.delta_engine__DOT__w_col), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,1 ,5,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"w_data", &(TOP.delta_engine__DOT__w_data), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,1 ,7,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"w_row", &(TOP.delta_engine__DOT__w_row), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,1 ,4,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"w_we", &(TOP.delta_engine__DOT__w_we), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_delta_engine.varInsert(__Vfinal,"y", &(TOP.delta_engine__DOT__y), false, VLVT_WDATA,VLVD_NODIR|VLVF_PUB_RW,1, 1023,0);
        __Vscope_delta_engine__unnamedblk1.varInsert(__Vfinal,"k", &(TOP.delta_engine__DOT__unnamedblk1__DOT__k), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY,1 ,31,0);
        __Vscope_delta_engine__unnamedblk2.varInsert(__Vfinal,"k", &(TOP.delta_engine__DOT__unnamedblk2__DOT__k), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY,1 ,31,0);
    }
}
