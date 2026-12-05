from data_acquisition import get_data
from radar_display import show_radar, show_radar_live
from sweep_plotting import plot_sweep

SERIAL_PORT = "/dev/ttyACM0"
BAUD_RATE = 115200

def main():
    print("\nDC Motor Data Tool")
    print("1 - Acquire new data")
    print("2 - Radar display (replay saved data)")
    print("3 - Radar display (live)")
    print("4 - Plot sweep tracking")
    choice = input("Select 1-4: ").strip()

    if choice == "1":
        get_data(SERIAL_PORT, BAUD_RATE)
    elif choice == "2":
        show_radar()
    elif choice == "3":
        show_radar_live(SERIAL_PORT, BAUD_RATE)
    elif choice == "4":
        plot_sweep()
    else:
        print("Invalid selection.")

if __name__ == "__main__":
    main()
