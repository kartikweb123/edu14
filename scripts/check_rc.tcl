set root [file normalize [file join \
    [file dirname [info script]] ..]]

read_lef $root/libs.tech/openroad/edu14_tech.lef

read_lef $root/libs.ref/edu14_sc/lef/edu14_sc.lef

read_liberty \
    $root/libs.ref/edu14_sc/lib/edu14_sc__tt_025C_0v80.lib

read_verilog $root/build/dff_test_mapped.v

link_design dff_test

report_units

source $root/libs.tech/openroad/rc.tcl

puts "\nEDU14 RC CONFIGURATION PASS"
