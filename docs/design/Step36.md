# A03 · Step 36 · Radio firmware feasibility

**Source paths identified. No accepted binaries yet.** Keep the default PA links and existing copper. The design uses standard radio firmware configured for three custom targets. The USB bridge still needs no custom firmware. Hardware snapshot 5b5c380. Source baseline [Silicon Labs Simplicity SDK 2025.6.3](https://github.com/SiliconLabs/simplicity_sdk/tree/b41bec3ff2485199c1a5a9995b3e649e118c1b8d), pinned for reproducibility, not a claim of latest release. The [17 file hashes and paths](../../checks/Sources36.sha256) identify the exact inputs. Treat a different SDK as a new review.

## Application profiles

All signals below use the module perspective. Select the SDK device ID without the ordering suffix. Check the actual device and revision over SWD before writing. Use the module oscillator, PA and regulator configuration. Both module clock headers disable LFXO. Check generated clock selections, RF path, power limits and absence of development-board peripherals. Never load an unrelated vendor image based solely on chip family.

| Module and SDK target | SDK project | TX / RX | RTS / CTS | Host target |
|---|---|---|---|---|
| U15 MGM240PB32VNN | zigbee_ncp_uart_hw | PA05 / PA06 | PA07 / PA08 | UART0, Ember EZSP/ASH, 115200 8N1, hardware flow |
| U19 MGM240PB32VNN | ot-rcp | PA05 / PA06 | PA07 / PA08 | UART1, Spinel HDLC, 460800 8N1, hardware flow |
| U23 ZGM230SB27HGN | zwave_ncp_serial_api_controller | PA08 / PA09 | PA00 / PA10 wired, initially disabled | UART2, Serial API, 115200 8N1, US Long Range |

- U15/U19 use EUSART VCOM in these profiles. Explicitly set the Zigbee baud rate. The Thread sample already requests 460800. Both projects request CTS/RTS. Disable board VCOM enable and keep diagnostics off the data UART. Leave R82/R83/R91/R92 absent. [Zigbee2MQTT](https://www.zigbee2mqtt.io/guide/adapters/emberznet.html) lists the 8.2.x family. Use adapter ember with rtscts enabled. Match the OTBR radio URL to UART1 and enable uart-flow-control. Verify actual protocol versions on the Pi.
- U23 uses the [controller workspace](https://github.com/SiliconLabs/simplicity_sdk/blob/b41bec3ff2485199c1a5a9995b3e649e118c1b8d/protocol/z-wave/workspaces/zwave_ncp_serial_api_controller_otw.slcw). Confirm central static controller role. The serial path runs from comm_interface.c through SerialAPI_get_uart_config_ext and serial_api_config.h. It uses USART0, PA08/09 and 115200 8N1. Audit LED0/1 and board support dependencies. Do not assume a BRD4205B demo is deployable. The inspected demo catalog names EU images. Select US_LR for the US build and read back the active region before inclusion. [Silicon Labs](https://docs.silabs.com/z-wave/8.1.2/zwave-api/zwave-radio-configuration) documents the manufacturing token precedence in newer SDKs. Confirm behavior in the selected build. Preserve tokens and NVM.

## Loader mismatch reproduced

The SDK ZGM device declares SDID 210. The Series 2 serial component recommends the UART driver for this device. In the OTW project without hardware_board the [custom header](https://github.com/SiliconLabs/simplicity_sdk/blob/b41bec3ff2485199c1a5a9995b3e649e118c1b8d/protocol/z-wave/platform/SiliconLabs/PAL/BootLoader/config/btl_uart_driver_cfg_custom_board.h) defaults to PA00/01. PA00 routes to the bridge CTS input and PA01 shares SWCLK. A working application could therefore lose serial updates. The BRD4205B UART driver header uses PA08/09.

For the custom U23 loader include [zw_loader36.h](../../firmware/zw_loader36.h) before that header using the loader compiler's -include option or set equivalent pins in the generated project. Do not apply to the application or MGM loaders. Disable SL_VCOM_ENABLE in the project itself. The OTW project requests 1 while the isolated header says 0. Verify final definitions after generation. Keep signed upgrade enforcement and provision project-specific credentials through the supported process. Do not ship sample keys. Check application and loader memory maps, product metadata and update compatibility before programming.

| Loader | Required settings | Entry and recovery |
|---|---|---|
| U15/U19 bootloader-uart-xmodem | USART0 PA05/06, 115200, flow off, no board enable | Configure bootloader_gpio_activation for PC00 low. J7/J8 SWD. |
| U23 bootloader-uart-xmodem-zwave-otw | USART0 PA08/09, 115200, flow off, no board enable | Explicitly add and verify bootloader_gpio_activation for PB01 low. OTW sample does not directly list it. J9 SWD. |

Select SL_BTL_BUTTON_PORT and SL_BTL_BUTTON_PIN with LOW polarity. Confirm the component is linked. GPIO2/3, 6/7 and 10/11 on U14 are reset/boot pairs. Reserve them in bridge configuration, idle high. Disable alternate RS485/clock on these pairs. Check [Linux cp2108_gpio_init](https://github.com/torvalds/linux/blob/master/drivers/usb/serial/cp210x.c) support and actual gpiochip mapping on the Pi. DTR does not reset these radios. Test GPIO entry with USB awake, then test SWD with USB absent. Restore host flow control and baud after loader exit.

## Reproduction and remaining work

Run from the repository root with Python 3 and host GCC. The SDK comparison requires the pinned source tree with original line endings. It uses the host preprocessor only.

```sh
python3 tools/firmware36.py
python3 tools/test_firmware36.py
python3 tools/firmware36.py --sdk /path/to/simplicity_sdk
```

[Results](../../checks/Firmware36.txt) include an intentional rejection of the unmodified custom transport. The isolated override passed. The synthetic tests cover missing and wrong macros for all five profiles. No SDK generator, ARM toolchain, Commander, target hardware or signed build was available for this run.

1. Generate three applications and two loader profiles using the complete SDK and matching tools. Resolve all unassigned pins. Save build commands and maps. Check that no debug pin is reused.
2. Using each target's compiler flags and includes, preprocess the relevant configuration headers with -E -dM. Include the GPIO activation header in loader probes. Run `python3 tools/firmware36.py --macros PROFILE dump.txt` for zb, thr, zw, mg-boot and zw-boot separately. The checker expects the SDK's literal macro spellings. Inspect aliases manually. It checks selected definitions only. Verify the Z-Wave baud and region separately.
3. Record tool versions, target, build logs, map, artifact hashes and host versions. With external 12 V and sense-only VTref, identify the parts and preserve existing state before initial SWD programming. Test loader entry, exit and a compatible update on each isolated test network. Verify EZSP version, Spinel capabilities, Serial API controller role and region, then simultaneous traffic, suspend and recovery. Keep ordering on hold pending build evidence and Step 35 process review.
