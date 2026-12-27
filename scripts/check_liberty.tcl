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

report_units

puts "\nEDU14 LIBERTY LOAD PASS"
