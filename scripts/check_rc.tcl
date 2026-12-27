set root [file normalize [file join \
    [file dirname [info script]] ..]]

read_lef $root/libs.tech/openroad/edu14_tech.lef

read_lef $root/libs.ref/edu14_sc/lef/edu14_sc.lef

set corner "tt_025C_0v80"
if {[info exists ::env(EDU14_CORNER)]} {
    set corner $::env(EDU14_CORNER)
}

read_liberty \
    $root/libs.ref/edu14_sc/lib/edu14_sc__${corner}.lib

read_verilog $root/build/dff_test_mapped.v

link_design dff_test

report_units

set rc_file $root/libs.tech/openroad/rc_${corner}.tcl
source $rc_file

puts "\nEDU14 RC CONFIGURATION PASS"
