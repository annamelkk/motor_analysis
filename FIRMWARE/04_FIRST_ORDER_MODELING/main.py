from data_acquisition import get_data
from data_plotting import plot_data
from model_fitting import fit_model

SERIAL_PORT = "/dev/ttyACM0"
BAUD_RATE = 115200

def main():
    print("\nDC Motor Data Tool")
    print("1 - Acquire new data")
    print("2 - Plot saved data")
    print("3 - Fit first-order model")
    choice = input("Select 1, 2 or 3: ").strip()

    if choice == "1":
        get_data(SERIAL_PORT, BAUD_RATE)
    elif choice == "2":
        plot_data()
    elif choice == "3":
        fit_model()
    else:
        print("Invalid selection.")

if __name__ == "__main__":
    main()
