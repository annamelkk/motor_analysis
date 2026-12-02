import csv
import matplotlib.pyplot as plt
import numpy as np

'''
plots the data from the curr_data.csv file
currently accepts 8 columns (time + 7 for data)
plots all columns on the same graph
gives options to change limits on x and y axes
    and places of ticks on x and y axes
'''
def plot_data():

    num_of_cols = 3

    # CSV file to read data from
    csv_file_path = 'curr_data.csv'

    # Lists to store the data
    time = []
    data1 = [] # duty
    data2 = [] # RPM
    data3 = [] # steady state for duty
    data4 = []
    data5 = []
    data6 = []
    data7 = []

    # Read data from the CSV file
    with open(csv_file_path, mode='r') as csv_file:
        csv_reader = csv.reader(csv_file)

        for row in csv_reader:
            if len(row) >= num_of_cols:
                try:
                    time.append(float(row[0]))
                    data1.append(float(row[1]))
                    data2.append(float(row[2]))
                    # data3.append(float(row[3]))
                    # data4.append(float(row[4]))
                    # data5.append(float(row[5]))
                    # data6.append(float(row[6]))
                    # data7.append(float(row[7]))
                except ValueError:
                    print(f"Skipping row: {row}")

    data3 = np.empty_like(data2)
    for i in range(len(data2)):
        j = i + 14 - (i % 15)
        data3[i] = np.mean(data2[j-2:j+1])
    
    plt.figure(figsize=(10, 6))

    # select variables to plot
    plt.plot(time, data1, label='DUTY')
    plt.plot(time, data2, label='RPM')
    plt.plot(time, data3, label='steady_state')
    # plt.plot(time, data3, label='steady_state')
    # plt.plot(time, data4, label='Control signal')
    # plt.plot(time, data5, label='5')
    # plt.plot(time, data6, label='6')
    # plt.plot(time, data7, label='7')


    x_min = 0
    x_max = 154000

    y_min = -100
    y_max = 100

    plt.xlim(x_min, x_max)
    plt.ylim(y_min, y_max)
    #
    # plt.xticks(np.arange(x_min, x_max, 1))
    # plt.yticks(np.arange(y_min, y_max, 1))

    plt.xlabel('Time')
    plt.ylabel('')
    plt.title('DC Motor data')

    plt.legend()

    plt.grid(True)
    plt.show()
