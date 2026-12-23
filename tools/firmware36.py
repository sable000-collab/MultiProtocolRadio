"""Check the A03 board, optional pinned SDK files and effective preprocessor macros."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
if not __debug__:
    raise SystemExit("Assertions required")


def table(name):
    with (root / 'project' / (name + '.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def board():
    nets = {p: r['Net'] for r in table('Connections') for p in r['Pins'].split()}
    bom = {r['Ref']: r for r in table('BOM')}
    def same(*pins):
        assert len({nets[p] for p in pins}) == 1, pins
    for i, (u, tx, ret, link, reset) in enumerate([
            (15, 57, 84, 80, 38), (19, 49, 93, 89, 32), (23, 16, 98, None, 28)]):
        mod = f'U{u}'
        buf = f'U{u+1}.'
        hdr = f'J{7+i}.'
        if link:
            assert bom[mod]['Value'] == 'MGM240PB32VNN3'
            pins = {r['Pin']: mod+'.'+r['Pad'] for r in table('MGM240P') if r['U'] == mod}
            for j in range(4):
                r = bom[f'R{link+j}']
                assert r['Value'] == '0' and r['Assembly'] == ('FIT' if j < 2 else 'DNP')
            same(pins['PA05'], f'R{link+1}.2')
            same(pins['PA06'], f'R{link}.2')
            same(f'R{link+1}.1', buf+'11')
            same(f'R{link}.1', buf+'13')
            rts, cts, boot = 'PA07', 'PA08', 'PC00'
        else:
            assert bom[mod]['Value'] == 'ZGM230SB27HGN3'
            pins = {r['Function']: mod+'.'+r['U23 pad'] for r in table('ZGM230S')}
            same(pins['PA08'], buf+'11')
            same(pins['PA09'], buf+'13')
            rts, cts, boot = 'PA00', 'PA10', 'PB01'
        same(pins[rts], buf+'10')
        same(pins[cts], buf+'12')
        for j in range(2):
            out, back = 42+3*i+j, ret+j
            assert all(bom[f'R{x}']['Assembly'] == 'FIT' for x in (out, back))
            same(f'U14.{tx-2*j}', f'R{out}.1')
            same(f'R{out}.2', buf+str(2+j))
            same(buf+str(4+j), f'R{back}.1')
            same(f'R{back}.2', f'U14.{tx-1-2*j}')
        for j, pad in enumerate(['PA01','PA02','PA03']):
            same(pins[pad], hdr+str((3,4,6)[j]))
        for j in range(2):
            gate = f'U{27+j}.'
            same(f'U14.{reset-j}', gate+str((5,9,12)[i]))
            same(gate+str((6,8,11)[i]), f'U{u+2+j}.2')
        same(pins[boot], f'U{u+3}.4')
        same(hdr+'5', f'U{u+2}.4', pins['RESETn'])
        print(f'PASS {mod} UART{i} data, flow, J{7+i} debug, reset and {boot} boot path')


def check(text, mode):
    values = dict(re.findall(r'^#define[ \t]+(\w+)[ \t]+(\S+)', text, re.M))
    def expect(k, *options):
        if values.get(k) not in options:
            raise ValueError(f'{k}: expected {options}, got {values.get(k)}')
    zw = mode.startswith('zw')
    if mode.endswith('boot'):
        expect('SL_BTL_BUTTON_PORT', *(['SL_GPIO_PORT_B','gpioPortB'] if zw else ['SL_GPIO_PORT_C','gpioPortC']))
        expect('SL_BTL_BUTTON_PIN', '1' if zw else '0')
        expect('SL_GPIO_ACTIVATION_POLARITY', 'LOW')
    if mode.endswith(('boot','transport')):
        prefix = 'SL_SERIAL_UART'
        expect(prefix+'_PERIPHERAL', 'USART0')
        expect(prefix+'_BAUD_RATE', '115200')
        expect(prefix+'_FLOW_CONTROL', '0')
        expect('SL_VCOM_ENABLE', '0')
    elif zw:
        prefix = 'SERIAL_API'
        expect(prefix+'_PERIPHERAL', 'USART0')
    else:
        prefix = 'SL_IOSTREAM_EUSART_VCOM'
        expect(prefix+'_BAUDRATE', '115200' if mode == 'zb' else '460800')
        expect(prefix+'_FLOW_CONTROL_TYPE', 'SL_IOSTREAM_EUSART_UART_FLOW_CTRL_CTS_RTS')
    pins = {'TX':8,'RX':9} if zw else {'TX':5,'RX':6}
    if mode in ('zb','thr'):
        pins.update(RTS=7, CTS=8)
    for name, pin in pins.items():
        expect(prefix+'_'+name+'_PORT', 'SL_GPIO_PORT_A','gpioPortA')
        expect(prefix+'_'+name+'_PIN', str(pin))


def sdk(folder):
    sources = {}
    lines = (root/'checks/Sources36.sha256').read_text().splitlines()
    for line in lines:
        sha, path = line.split()
        raw = (folder/path).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == sha, path
        sources[path] = folder/path
    print('PASS pinned SDK file hashes:', len(lines))
    def preprocess(name, *opts):
        target, = [v for v in sources.values() if v.name == name]
        return subprocess.check_output(['gcc','-E','-dM','-x','c',*opts,str(target)], text=True)
    check(preprocess('btl_uart_driver_cfg.h'), 'zw-transport')
    print('PASS BRD4205B USART0 loader transport')
    name = 'btl_uart_driver_cfg_custom_board.h'
    try:
        check(preprocess(name), 'zw-transport')
    except ValueError as err:
        assert 'TX_PIN' in str(err)
        print('EXPECTED REJECT custom default:', err)
    else:
        raise AssertionError('default unexpectedly accepted')
    check(preprocess(name, '-include', str(root/'firmware/zw_loader36.h')), 'zw-transport')
    print('PASS custom USART0 transport with A03 override, GPIO activation still required')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sdk', type=Path)
    p.add_argument('--macros', nargs=2, metavar=('PROFILE','DUMP'))
    args = p.parse_args()
    board()
    if args.sdk:
        sdk(args.sdk)
    if args.macros:
        profile, path = args.macros
        if profile not in ('zb','thr','zw','mg-boot','zw-boot'):
            p.error('Use zb, thr, zw, mg-boot or zw-boot')
        check(Path(path).read_text(), profile)
        print('PASS selected effective macros:', profile)
