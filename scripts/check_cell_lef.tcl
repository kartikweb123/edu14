
set root [file normalize [file join \
    [file dirname [info script]] ..]]

read_lef $root/libs.tech/openroad/edu14_tech.lef
read_lef $root/libs.ref/edu14_sc/lef/edu14_sc.lef

set db [ord::get_db]
set count 0
set physical_count 0

puts "\n=== STANDARD CELL LIBRARY ==="

foreach lib [$db getLibs] {
    foreach master [$lib getMasters] {
        incr count

        set name [$master getName]
        set width [$master getWidth]
        set height [$master getHeight]

        if {$height != 576} {
            error "Invalid cell height: $name"
        }

        if {$width % 80 != 0} {
            error "Invalid site alignment: $name"
        }

        if {[regexp {^(TAP|ENDCAP|FILL|DECAP)_} $name]} {
            incr physical_count
        }

        puts [format "%-18s width=%-6d height=%d" \
            $name $width $height]
    }
}

puts "\n=== LIBRARY SUMMARY ==="
puts "Total cells   : $count"
puts "Physical only : $physical_count"
puts "Logical cells : [expr {$count - $physical_count}]"

if {$count != 300} {
    error "Incorrect cell count"
}

if {$physical_count != 14} {
    error "Incorrect physical cell count"
}

puts "\nEDU14 STANDARD CELL LEF PASS"

