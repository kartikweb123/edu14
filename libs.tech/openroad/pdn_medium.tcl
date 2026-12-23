# EDU14 PDN profile: medium

add_global_connection -net VDD -inst_pattern {.*} -pin_pattern {^VDD$} -power
add_global_connection -net VSS -inst_pattern {.*} -pin_pattern {^VSS$} -ground

global_connect

set_voltage_domain -name CORE -power VDD -ground VSS

define_pdn_grid -name core_grid -voltage_domains CORE

add_pdn_stripe -grid core_grid -layer met1 -width 0.048 -followpins

add_pdn_stripe -grid core_grid -layer met4 -width 0.16 -pitch 8.0 -spacing 0.32 -offset 0.4
add_pdn_stripe -grid core_grid -layer met5 -width 0.24 -pitch 8.0 -spacing 0.48 -offset 0.4
add_pdn_stripe -grid core_grid -layer met10 -width 0.72 -pitch 24.0 -spacing 1.44 -offset 1.2
add_pdn_stripe -grid core_grid -layer met11 -width 0.72 -pitch 24.0 -spacing 1.44 -offset 1.2

add_pdn_connect -grid core_grid -layers {met1 met4}
add_pdn_connect -grid core_grid -layers {met4 met5}
add_pdn_connect -grid core_grid -layers {met5 met10}
add_pdn_connect -grid core_grid -layers {met10 met11}

pdngen

check_power_grid -net VDD
check_power_grid -net VSS

puts "EDU14 PDN MEDIUM COMPLETED"
