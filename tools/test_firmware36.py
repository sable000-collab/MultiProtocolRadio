"""Synthetic positive/negative tests for the macro reader, no DUT or SDK required."""
import unittest
from firmware36 import check


class TestProfiles(unittest.TestCase):
    def test_effective_config(self):
        for profile in ('zb','thr','zw','mg-boot','zw-boot'):
            with self.subTest(profile=profile):
                zw = profile.startswith('zw')
                if profile.endswith('boot'):
                    prefix = 'SL_SERIAL_UART'
                    cfg = {'SL_VCOM_ENABLE':0, 'SL_BTL_BUTTON_PORT':'gpioPortB' if zw else 'gpioPortC',
                           'SL_BTL_BUTTON_PIN':int(zw), 'SL_GPIO_ACTIVATION_POLARITY':'LOW',
                           prefix+'_BAUD_RATE':115200, prefix+'_FLOW_CONTROL':0,
                           prefix+'_PERIPHERAL':'USART0'}
                elif zw:
                    prefix = 'SERIAL_API'
                    cfg = {'SERIAL_API_PERIPHERAL':'USART0'}
                else:
                    prefix = 'SL_IOSTREAM_EUSART_VCOM'
                    cfg = {prefix+'_BAUDRATE':460800 if profile == 'thr' else 115200,
                           prefix+'_FLOW_CONTROL_TYPE':'SL_IOSTREAM_EUSART_UART_FLOW_CTRL_CTS_RTS'}
                pins = [8,9] if zw else [5,6,7,8] if profile in ('zb','thr') else [5,6]
                for signal, n in zip(('TX','RX','RTS','CTS'),pins):
                    cfg[prefix+'_'+signal+'_PORT'] = 'SL_GPIO_PORT_A'
                    cfg[prefix+'_'+signal+'_PIN'] = n
                def dump(d):
                    return '#define EMPTY\n'+''.join(f'#define {k} {v}\n' for k,v in d.items())
                check(dump(cfg), profile)
                for key in cfg:
                    with self.assertRaises(ValueError):
                        check(dump({**cfg, key:'wrong'}), profile)
                    with self.assertRaises(ValueError):
                        check(dump({k:v for k,v in cfg.items() if k != key}), profile)


if __name__ == '__main__':
    unittest.main()
