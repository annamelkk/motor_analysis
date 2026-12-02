from data_acquisition import get_data
from data_plotting import plot_data

SERIAL_PORT = 'COM4'   # select com port
BAUD_RATE = 115200      # write down your baud rate

# uncomment which one is going to be used
# get_data(SERIAL_PORT, BAUD_RATE)
plot_data()