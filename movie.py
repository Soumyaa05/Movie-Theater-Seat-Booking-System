import tkinter as tk
from tkinter import messagebox, ttk


class MovieTheaterApp:
    SEAT_ROWS = 6
    SEAT_COLUMNS = 8
    TICKET_PRICE = 12.00  # Fixed ticket price in dollars

    def __init__(self, root):
        self.root = root
        self.root.title("Movie Theater Seat Booking System")
        #self.root.resizable(False, False)

        # Data
        self.movies = ["Movie A", "Movie B", "Movie C"]
        self.showtimes = ["10:00 AM", "1:00 PM", "4:00 PM", "7:00 PM"]

        # Tracking booked seats per movie per showtime
        # Structure: { (movie, showtime) : set of booked seat IDs }
        self.booked_seats = {}

        # List of booking records, each is a dict
        self.booking_records = []

        # Selected seats currently (for booking)
        self.selected_seats = set()

        # UI Elements
        self.create_widgets()

    def create_widgets(self):
        # Top frame holds movie/showtime selectors and user details
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=10, padx=10, fill='x')

        # Left side of top frame – movie and showtime
        movie_show_frame = tk.Frame(top_frame)
        movie_show_frame.pack(side=tk.LEFT, anchor="n")

        tk.Label(movie_show_frame, text="Select a Movie:", font=("Arial", 12)).grid(row=0, column=0, sticky="w")
        self.selected_movie = tk.StringVar(value=self.movies[0])
        movie_menu = tk.OptionMenu(movie_show_frame, self.selected_movie, *self.movies, command=self.on_selection_change)
        movie_menu.config(width=15)
        movie_menu.grid(row=0, column=1, sticky="w", padx=10, pady=2)

        tk.Label(movie_show_frame, text="Select Showtime:", font=("Arial", 12)).grid(row=1, column=0, sticky="w")
        self.selected_showtime = tk.StringVar(value=self.showtimes[0])
        showtime_menu = tk.OptionMenu(movie_show_frame, self.selected_showtime, *self.showtimes,
                                     command=self.on_selection_change)
        showtime_menu.config(width=15)
        showtime_menu.grid(row=1, column=1, sticky="w", padx=10, pady=2)

        # Right side of top frame – user details
        user_details_frame = tk.Frame(top_frame)
        user_details_frame.pack(side=tk.LEFT, anchor="n", padx=40)

        tk.Label(user_details_frame, text="Name:", font=("Arial", 12)).grid(row=0, column=0, sticky="e", padx=5, pady=4)
        self.name_entry = tk.Entry(user_details_frame, font=("Arial", 12), width=30)
        self.name_entry.grid(row=0, column=1, padx=5, pady=4)

        tk.Label(user_details_frame, text="Email:", font=("Arial", 12)).grid(row=1, column=0, sticky="e", padx=5, pady=4)
        self.email_entry = tk.Entry(user_details_frame, font=("Arial", 12), width=30)
        self.email_entry.grid(row=1, column=1, padx=5, pady=4)

        tk.Label(user_details_frame, text="Phone:", font=("Arial", 12)).grid(row=2, column=0, sticky="e", padx=5, pady=4)
        self.phone_entry = tk.Entry(user_details_frame, font=("Arial", 12), width=30)
        self.phone_entry.grid(row=2, column=1, padx=5, pady=4)

        # Middle frame holds seats grid and ticket info
        middle_frame = tk.Frame(self.root)
        middle_frame.pack(padx=10, pady=10, fill='x')

        # Seats label
        seats_label = tk.Label(middle_frame, text="Select Your Seats:", font=("Arial", 14, "bold"))
        seats_label.pack(pady=(0, 5))

        # Seat selection frame and grid
        seats_frame = tk.Frame(middle_frame)
        seats_frame.pack()

        self.seat_buttons = {}
        for row in range(self.SEAT_ROWS):
            for col in range(self.SEAT_COLUMNS):
                seat_id = f"{chr(65 + row)}{col + 1}"  # E.g. A1, B5, ...
                btn = tk.Button(
                    seats_frame,
                    text=seat_id,
                    width=4,
                    height=2,
                    relief=tk.RAISED,
                    bg="#D3D3D3",
                    command=lambda sid=seat_id: self.toggle_seat_selection(sid)
                )
                btn.grid(row=row, column=col, padx=6, pady=6)
                self.seat_buttons[seat_id] = btn

        # Ticket info frame (count and price)
        ticket_info_frame = tk.Frame(middle_frame)
        ticket_info_frame.pack(pady=10)

        self.ticket_count_label = tk.Label(ticket_info_frame, text="Tickets Selected: 0", font=("Arial", 12))
        self.ticket_count_label.pack(side=tk.LEFT, padx=10)

        self.total_price_label = tk.Label(ticket_info_frame, text=f"Total Price: $0.00", font=("Arial", 12, "bold"))
        self.total_price_label.pack(side=tk.LEFT, padx=10)

        # Book button under seats
        self.book_button = tk.Button(middle_frame, text="Book Selected Seats", font=("Arial", 12, "bold"),
                                     command=self.book_selected_seats)
        self.book_button.pack(pady=10)

        # Bottom frame - saved bookings list + generate slip
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(padx=10, pady=10, fill='both', expand=True)

        saved_label = tk.Label(bottom_frame, text="Saved Bookings:", font=("Arial", 14, "bold"))
        saved_label.pack(anchor="w")

        # Frame for treeview + scrollbar
        tree_frame = tk.Frame(bottom_frame)
        tree_frame.pack(fill='both', expand=True, pady=5)

        columns = ("Name", "Movie", "Showtime", "Seats", "Tickets", "Total Price")
        self.bookings_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', selectmode='browse')
        for col in columns:
            self.bookings_tree.heading(col, text=col)
            self.bookings_tree.column(col, width=100, anchor='center')
        self.bookings_tree.pack(side=tk.LEFT, fill='both', expand=True)

        # Add vertical scrollbar to treeview
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.bookings_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill='y')
        self.bookings_tree.configure(yscrollcommand=scrollbar.set)

        # Button to generate slip for selected booking
        slip_btn_frame = tk.Frame(bottom_frame)
        slip_btn_frame.pack(fill='x')

        self.generate_slip_button = tk.Button(slip_btn_frame, text="Generate Slip for Selected Booking",
                                              command=self.generate_slip_for_selected_booking)
        self.generate_slip_button.pack(side=tk.RIGHT, padx=5, pady=5)

        # Initialize seat availability display
        self.update_seat_availability()

    def on_selection_change(self, _event=None):
        # Clear current selection
        self.selected_seats.clear()
        self.update_seat_availability()
        self.update_ticket_info()

    def update_seat_availability(self):
        movie = self.selected_movie.get()
        showtime = self.selected_showtime.get()
        key = (movie, showtime)
        booked = self.booked_seats.get(key, set())

        for seat_id, btn in self.seat_buttons.items():
            if seat_id in booked:
                btn.config(state=tk.DISABLED, bg="#8B0000", fg="white", relief=tk.SUNKEN)  # Booked seats - dark red
            else:
                btn.config(state=tk.NORMAL, bg="#D3D3D3", fg="black", relief=tk.RAISED)

        self.update_ticket_info()

    def toggle_seat_selection(self, seat_id):
        if seat_id in self.selected_seats:
            # Deselect seat
            self.selected_seats.remove(seat_id)
            self.seat_buttons[seat_id].config(bg="#D3D3D3")
        else:
            self.selected_seats.add(seat_id)
            self.seat_buttons[seat_id].config(bg="#33C3F0")  # Light blue for selected
        self.update_ticket_info()

    def update_ticket_info(self):
        count = len(self.selected_seats)
        total_price = count * self.TICKET_PRICE
        self.ticket_count_label.config(text=f"Tickets Selected: {count}")
        self.total_price_label.config(text=f"Total Price: ${total_price:.2f}")

    def validate_user_details(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()

        if not name:
            messagebox.showerror("Input Error", "Please enter your name.")
            return False
        if not email or "@" not in email or "." not in email:
            messagebox.showerror("Input Error", "Please enter a valid email address.")
            return False
        if not phone or not phone.isdigit() or len(phone) < 7:
            messagebox.showerror("Input Error", "Please enter a valid phone number (digits only).")
            return False
        return True

    def book_selected_seats(self):
        if not self.selected_seats:
            messagebox.showwarning("No Seats Selected", "Please select at least one seat to book.")
            return

        if not self.validate_user_details():
            return

        movie = self.selected_movie.get()
        showtime = self.selected_showtime.get()
        key = (movie, showtime)

        booked = self.booked_seats.get(key, set())
        unavailable_seats = booked.intersection(self.selected_seats)
        if unavailable_seats:
            messagebox.showerror("Seats Unavailable",
                                 f"Seats {', '.join(unavailable_seats)} are already booked. Please reselect seats.")
            self.selected_seats.clear()
            self.update_seat_availability()
            self.update_ticket_info()
            return

        booked.update(self.selected_seats)
        self.booked_seats[key] = booked
        seats_str = ", ".join(sorted(self.selected_seats))
        total_price = len(self.selected_seats) * self.TICKET_PRICE

        # Save booking record
        record = {
            "name": self.name_entry.get().strip(),
            "email": self.email_entry.get().strip(),
            "phone": self.phone_entry.get().strip(),
            "movie": movie,
            "showtime": showtime,
            "seats": seats_str,
            "tickets": len(self.selected_seats),
            "total_price": total_price
        }
        self.booking_records.append(record)

        # Update booking list display
        self.update_booking_list()

        # Clear selection and update UI
        self.selected_seats.clear()
        self.update_seat_availability()
        self.update_ticket_info()
        self.clear_user_inputs()

        # Show slip in popup
        slip_text = self.create_slip_text(record)
        self.show_booking_slip(slip_text)

    def update_booking_list(self):
        # Clear existing treeview items
        for item in self.bookings_tree.get_children():
            self.bookings_tree.delete(item)
        # Insert all booking records
        for i, record in enumerate(self.booking_records):
            self.bookings_tree.insert('', 'end', iid=str(i), values=(
                record["name"],
                record["movie"],
                record["showtime"],
                record["seats"],
                record["tickets"],
                f"${record['total_price']:.2f}"
            ))

    def clear_user_inputs(self):
        self.name_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)

    def create_slip_text(self, record):
        # Create formatted slip text from record dict
        slip = (f"--- Movie Theater Booking Slip ---\n\n"
                f"Name: {record['name']}\n"
                f"Email: {record['email']}\n"
                f"Phone: {record['phone']}\n\n"
                f"Movie: {record['movie']}\n"
                f"Showtime: {record['showtime']}\n"
                f"Seats Booked: {record['seats']}\n"
                f"Tickets: {record['tickets']}\n"
                f"Price per Ticket: ${self.TICKET_PRICE:.2f}\n"
                f"Total Price: ${record['total_price']:.2f}\n\n"
                f"Thank you for your booking!")
        return slip

    def show_booking_slip(self, text):
        slip_window = tk.Toplevel(self.root)
        slip_window.title("Booking Slip")
        slip_window.resizable(False, False)

        label = tk.Label(slip_window, text="Booking Confirmation Slip", font=("Arial", 14, "bold"))
        label.pack(pady=10)

        text_widget = tk.Text(slip_window, width=50, height=15, font=("Courier", 11))
        text_widget.pack(padx=10, pady=10)
        text_widget.insert(tk.END, text)
        text_widget.config(state=tk.DISABLED)

        close_button = tk.Button(slip_window, text="Close", command=slip_window.destroy)
        close_button.pack(pady=10)

        self.center_window(slip_window)

    def generate_slip_for_selected_booking(self):
        sel = self.bookings_tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a booking to generate the slip.")
            return
        index = int(sel[0])
        record = self.booking_records[index]
        slip_text = self.create_slip_text(record)
        self.show_booking_slip(slip_text)

    def center_window(self, window):
        window.update_idletasks()
        w = window.winfo_width()
        h = window.winfo_height()
        ws = window.winfo_screenwidth()
        hs = window.winfo_screenheight()
        x = (ws // 2) - (w // 2)
        y = (hs // 2) - (h // 2)
        window.geometry(f'{w}x{h}+{x}+{y}')


if __name__ == "__main__":
    root = tk.Tk()
    app = MovieTheaterApp(root)
    root.mainloop()
