
set root [file normalize [file join \
    [file dirname [info script]] ..]]

read_lef $root/libs.tech/openroad/edu14_tech.lef

set tech [ord::get_db_tech]

set routing_count 0
set cut_count 0

puts "\n=== TECHNOLOGY LAYERS ==="

foreach layer [$tech getLayers] {
    set name [$layer getName]
    set type [$layer getType]

    if {$type eq "ROUTING"} {
        incr routing_count

        puts [format "%-8s %-10s %-12s width=%-5d pitch=%d" \
            $name \
            $type \
            [$layer getDirection] \
            [$layer getWidth] \
            [$layer getPitch]]

    } elseif {$type eq "CUT"} {
        incr cut_count

        puts [format "%-8s %-10s" $name $type]
    }
}

puts "\n=== DEFAULT VIAS ==="

set via_count 0

foreach via [$tech getVias] {
    puts [$via getName]
    incr via_count
}

puts "\n=== TECHNOLOGY SUMMARY ==="

puts "Routing layers : $routing_count"
puts "Cut layers     : $cut_count"
puts "Fixed vias     : $via_count"

if {$routing_count != 15} {
    error "Incorrect routing layer count"
}

if {$cut_count != 14} {
    error "Incorrect cut layer count"
}

if {$via_count != 14} {
    error "Incorrect fixed via count"
}

puts "\nEDU14 TECHNOLOGY LEF PASS"

