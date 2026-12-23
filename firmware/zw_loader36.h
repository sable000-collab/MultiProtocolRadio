/* A03 custom-board USART0 only. Include before the SDK custom UART header.
 * This does not configure GPIO activation, clocks or the application. */
#pragma once
#define SL_SERIAL_UART_TX_PORT SL_GPIO_PORT_A
#define SL_SERIAL_UART_TX_PIN 8
#define SL_SERIAL_UART_RX_PORT SL_GPIO_PORT_A
#define SL_SERIAL_UART_RX_PIN 9
