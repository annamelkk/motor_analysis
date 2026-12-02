import serial
import csv

'''
reads data from the serial port at the given baud rate
writes data from serial port into a csv file
if file is not empty, adds data at the end
'''
def get_data(SERIAL_PORT, BAUD_RATE):
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE)

    # file where data is going to be saved
    # if file is not empty data will be added at the end
    csv_file_path = 'curr_data.csv'

    with open(csv_file_path, mode='a', newline='') as csv_file:
        csv_writer = csv.writer(csv_file)

        try:
            while True:
                if ser.in_waiting > 0:
                    line = ser.readline().decode('utf-8').strip()

                    data = line.split(',')

                    csv_writer.writerow(data)

                    print(data)

        except KeyboardInterrupt:
            print("Stopping data collection.")

        finally:
            ser.close()
