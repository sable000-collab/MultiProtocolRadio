#!/usr/bin/env bash
# From a clean project root. Keep all logs, return failure if any gate fails.
set -eu
export OPENBLAS_NUM_THREADS=1
out=build/review34
mkdir -p "$out"
sch=project/SABLE-A03-09.kicad_sch
pcb=project/SABLE-A03-09.kicad_pcb
k=/usr/bin/python3
fail=0
: >"$out/status.txt"
run() {
    local tag=$1
    shift
    if "$@" >"$out/$tag.txt" 2>&1; then
        echo "PASS $tag"
    else
        echo "FAIL $tag"
        fail=1
    fi
}
{
run version kicad-cli version
run schematic kicad-cli sch erc --exit-code-violations -o "$out/ERC.txt" "$sch"
run netlist kicad-cli sch export netlist --format kicadxml -o "$out/net.xml" "$sch"
run radios "$k" tools/check_rf.py "$out/net.xml" project
run expansion "$k" tools/j3_check.py "$out/net.xml"
run parity kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations -o "$out/DRC.txt" "$pcb"
run assembly "$k" tools/assembly23.py
run components python3 tools/components25.py
run endpoints "$k" tools/endpoints34.py
run stencil "$k" tools/stencil31.py build/assembly23
run silk kicad-cli pcb export gerbers --no-protel-ext -l F.Silkscreen -o build/assembly23/ "$pcb"
run copper_mark "$k" tools/mark24.py build/assembly23
run placement "$k" tools/verify18.py
run service "$k" tools/service18.py
run uart3 "$k" tools/uart3_compare.py
run routing "$k" tools/audit16.py
run returns "$k" tools/returns19.py
run usb "$k" tools/usb27.py
run kelvin "$k" tools/kelvin30.py
run fixture "$k" tools/mechanical32.py
run sections "$k" tools/routes33.py
run impedance python3 tools/impedance33.py
run power python3 tools/power26.py
run bias python3 tools/bias28.py
run loop python3 tools/power29.py
run compare_loop cmp "$out/loop.txt" checks/Power29.txt
run damper python3 tools/damper30.py
run integration python3 tools/r5trace30.py --test
} >>"$out/status.txt"
cat "$out/status.txt"
exit "$fail"
