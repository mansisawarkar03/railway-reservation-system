import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import re
from queries import (register_passenger, login_passenger, get_stations,
                     search_trains, get_available_seats, calculate_fare,
                     get_available_seat_id, book_ticket, get_my_bookings,
                     cancel_booking, admin_get_all_bookings,
                     admin_get_all_passengers, admin_get_revenue,
                     admin_get_trains, admin_cancel_train, admin_add_train,
                     get_passenger_email)
from db_connection import get_connection
from email_service import (send_welcome_email, send_booking_confirmed_email,
                            send_booking_waitlisted_email, send_cancellation_email,
                            send_waitlist_promoted_email, send_train_cancelled_email)

# ─── GLOBAL VARIABLES ───────────────────────────────────
current_user_id = None
current_user_name = None
selected_train = None
selected_from = None
selected_to = None
selected_date = None

# ─── MAIN APP ───────────────────────────────────────────
root = tk.Tk()
root.title("Railway Reservation System")
root.geometry("600x780")
root.configure(bg="#f0f0f0")
root.resizable(False, False)

# ─── HELPER FUNCTIONS ───────────────────────────────────
def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()

def header(title):
    tk.Frame(root, bg="#534AB7", height=55).pack(fill="x")
    tk.Label(root, text="🚂 " + title, bg="#534AB7", fg="white",
             font=("Arial", 14, "bold")).place(x=0, y=12, width=600)

# ════════════════════════════════════════════════════════
#  SCREEN 1 — LOGIN / REGISTER
# ════════════════════════════════════════════════════════
def show_login():
    clear_screen()
    header("Railway Reservation System")

    frame = tk.Frame(root, bg="white", relief="flat", bd=1)
    frame.place(x=80, y=65, width=440, height=650)

    tk.Label(frame, text="Welcome Back!", font=("Arial", 18, "bold"),
             bg="white", fg="#333").place(x=20, y=15)
    tk.Label(frame, text="Login to your account", font=("Arial", 11),
             bg="white", fg="#888").place(x=20, y=47)

    tk.Label(frame, text="Email", font=("Arial", 10),
             bg="white", fg="#555").place(x=20, y=85)
    email_entry = tk.Entry(frame, font=("Arial", 11), relief="solid", bd=1)
    email_entry.place(x=20, y=105, width=400, height=33)

    tk.Label(frame, text="Password", font=("Arial", 10),
             bg="white", fg="#555").place(x=20, y=148)
    pass_entry = tk.Entry(frame, font=("Arial", 11), relief="solid",
                          bd=1, show="*")
    pass_entry.place(x=20, y=168, width=400, height=33)

    def do_login():
        global current_user_id, current_user_name
        result = login_passenger(email_entry.get(), pass_entry.get())
        if result:
            current_user_id = result[0]
            current_user_name = result[1]
            show_search()
        else:
            messagebox.showerror("Error", "Invalid email or password!")

    tk.Button(frame, text="Login", font=("Arial", 12, "bold"),
              bg="#534AB7", fg="white", relief="flat", cursor="hand2",
              command=do_login).place(x=20, y=215, width=400, height=38)

    tk.Frame(frame, bg="#ddd", height=1).place(x=20, y=270, width=400)
    tk.Label(frame, text="Don't have an account? Register below",
             font=("Arial", 10), bg="white", fg="#888").place(x=75, y=282)

    tk.Label(frame, text="Full Name", font=("Arial", 10),
             bg="white", fg="#555").place(x=20, y=308)
    name_entry = tk.Entry(frame, font=("Arial", 11), relief="solid", bd=1)
    name_entry.place(x=20, y=328, width=190, height=33)

    tk.Label(frame, text="Phone", font=("Arial", 10),
             bg="white", fg="#555").place(x=230, y=308)
    phone_entry = tk.Entry(frame, font=("Arial", 11), relief="solid", bd=1)
    phone_entry.place(x=230, y=328, width=190, height=33)

    tk.Label(frame, text="Email", font=("Arial", 10),
             bg="white", fg="#555").place(x=20, y=370)
    reg_email = tk.Entry(frame, font=("Arial", 11), relief="solid", bd=1)
    reg_email.place(x=20, y=390, width=190, height=33)

    tk.Label(frame, text="Password", font=("Arial", 10),
             bg="white", fg="#555").place(x=230, y=370)
    reg_pass = tk.Entry(frame, font=("Arial", 11), relief="solid",
                        bd=1, show="*")
    reg_pass.place(x=230, y=390, width=190, height=33)

    tk.Label(frame, text="Date of Birth (YYYY-MM-DD)", font=("Arial", 10),
             bg="white", fg="#555").place(x=20, y=430)
    dob_entry = tk.Entry(frame, font=("Arial", 11), relief="solid", bd=1)
    dob_entry.place(x=20, y=450, width=190, height=33)

    tk.Label(frame, text="Gender", font=("Arial", 10),
             bg="white", fg="#555").place(x=230, y=430)
    gender_var = tk.StringVar(value="Male")
    ttk.Combobox(frame, textvariable=gender_var,
                 values=["Male", "Female", "Other"],
                 font=("Arial", 11), state="readonly").place(x=230, y=450,
                                                              width=190, height=33)

    def do_register():
        if not name_entry.get() or not reg_email.get() or not phone_entry.get() or not reg_pass.get() or not dob_entry.get():
            messagebox.showerror("Error", "Please fill all fields!")
            return
        if not phone_entry.get().isdigit() or len(phone_entry.get()) != 10:
            messagebox.showerror("Error", "Phone must be exactly 10 digits!")
            return
        if "@" not in reg_email.get() or "." not in reg_email.get():
            messagebox.showerror("Error", "Please enter a valid email!")
            return
        try:
            datetime.strptime(dob_entry.get(), '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Error", "DOB must be in YYYY-MM-DD format!")
            return
        success, msg = register_passenger(
            name_entry.get(), reg_email.get(), phone_entry.get(),
            dob_entry.get(), gender_var.get(), reg_pass.get()
        )
        if success:
            messagebox.showinfo("Success", "Registered! Please login now.")
            send_welcome_email(reg_email.get(), name_entry.get())
        else:
            messagebox.showerror("Error", msg)

    tk.Button(frame, text="Register", font=("Arial", 12, "bold"),
              bg="white", fg="#534AB7", relief="solid", bd=1,
              cursor="hand2", command=do_register).place(x=20, y=500,
                                                         width=400, height=38)

    tk.Button(frame, text="Admin Login →", font=("Arial", 10),
              bg="white", fg="#888", relief="flat",
              cursor="hand2", command=show_admin_login).place(x=150, y=550,
                                                              width=140, height=25)

# ════════════════════════════════════════════════════════
#  SCREEN 2 — SEARCH TRAINS
# ════════════════════════════════════════════════════════
def show_search():
    clear_screen()
    header("Search Trains")

    stations = get_stations()
    station_names = [s[1] for s in stations]
    station_map = {s[1]: s[0] for s in stations}

    frame = tk.Frame(root, bg="white")
    frame.place(x=40, y=70, width=520, height=600)

    tk.Label(frame, text=f"Welcome, {current_user_name}!",
             font=("Arial", 13, "bold"), bg="white", fg="#333").place(x=10, y=10)

    def do_logout():
        global current_user_id, current_user_name
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            current_user_id = None
            current_user_name = None
            show_login()

    tk.Button(frame, text="My Bookings", font=("Arial", 10),
              bg="white", fg="#534AB7", relief="solid", bd=1,
              cursor="hand2", command=show_my_bookings).place(x=280, y=5, width=110, height=28)

    tk.Button(frame, text="Logout", font=("Arial", 10),
              bg="white", fg="#A32D2D", relief="solid", bd=1,
              cursor="hand2", command=do_logout).place(x=400, y=5, width=110, height=28)

    tk.Label(frame, text="From Station", font=("Arial", 10),
             bg="white", fg="#555").place(x=10, y=45)
    from_var = tk.StringVar()
    from_cb = ttk.Combobox(frame, textvariable=from_var,
                           values=station_names, font=("Arial", 11), state="readonly")
    from_cb.place(x=10, y=65, width=240, height=33)

    tk.Label(frame, text="To Station", font=("Arial", 10),
             bg="white", fg="#555").place(x=270, y=45)
    to_var = tk.StringVar()
    to_cb = ttk.Combobox(frame, textvariable=to_var,
                         values=station_names, font=("Arial", 11), state="readonly")
    to_cb.place(x=270, y=65, width=240, height=33)

    tk.Label(frame, text="Journey Date (YYYY-MM-DD)", font=("Arial", 10),
             bg="white", fg="#555").place(x=10, y=110)
    date_entry = tk.Entry(frame, font=("Arial", 11), relief="solid", bd=1)
    date_entry.insert(0, datetime.today().strftime('%Y-%m-%d'))
    date_entry.place(x=10, y=130, width=240, height=33)

    results_frame = tk.Frame(frame, bg="white")
    results_frame.place(x=0, y=200, width=520, height=390)

    def do_search():
        for w in results_frame.winfo_children():
            w.destroy()

        # Date format validation
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', date_entry.get()):
            messagebox.showerror("Error", "Date must be in YYYY-MM-DD format!")
            return

        from_id = station_map.get(from_var.get())
        to_id = station_map.get(to_var.get())

        if not from_id or not to_id:
            messagebox.showerror("Error", "Please select both stations!")
            return

        if from_id == to_id:
            messagebox.showerror("Error", "From and To stations cannot be same!")
            return

        try:
            journey = datetime.strptime(date_entry.get(), '%Y-%m-%d')
            if journey.date() < datetime.today().date():
                messagebox.showerror("Error", "Journey date cannot be in the past!")
                return
        except ValueError:
            messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
            return

        trains = search_trains(from_id, to_id)

        if not trains:
            tk.Label(results_frame, text="No trains found!",
                     font=("Arial", 12), bg="white", fg="red").pack(pady=20)
            return

        tk.Label(results_frame, text=f"{len(trains)} train(s) found",
                 font=("Arial", 11, "bold"), bg="white", fg="#333").pack(anchor="w", pady=5)

        for train in trains:
            t_id, t_name, t_num, departs, arrives = train
            card = tk.Frame(results_frame, bg="#f8f8ff", relief="solid", bd=1)
            card.pack(fill="x", pady=5, padx=2)

            tk.Label(card, text=f"{t_name}  #{t_num}", font=("Arial", 11, "bold"),
                     bg="#f8f8ff", fg="#333").grid(row=0, column=0, padx=10, pady=5, sticky="w")
            tk.Label(card, text=f"Departs: {departs}  →  Arrives: {arrives}",
                     font=("Arial", 10), bg="#f8f8ff", fg="#666").grid(row=1, column=0,
                                                                        padx=10, sticky="w")

            def select(tid=t_id, tname=t_name, fi=from_id, ti=to_id):
                global selected_train, selected_from, selected_to, selected_date
                selected_train = (tid, tname)
                selected_from = fi
                selected_to = ti
                selected_date = date_entry.get()
                show_book()

            tk.Button(card, text="Select →", font=("Arial", 10),
                      bg="#534AB7", fg="white", relief="flat",
                      cursor="hand2", command=select).grid(row=0, column=1,
                                                           rowspan=2, padx=10, pady=8)
            card.columnconfigure(0, weight=1)

    tk.Button(frame, text="Search Trains", font=("Arial", 12, "bold"),
              bg="#534AB7", fg="white", relief="flat", cursor="hand2",
              command=do_search).place(x=270, y=130, width=240, height=33)

# ════════════════════════════════════════════════════════
#  SCREEN 3 — BOOK TICKET
# ════════════════════════════════════════════════════════
def show_book():
    clear_screen()
    header("Book Ticket")

    frame = tk.Frame(root, bg="white")
    frame.place(x=40, y=70, width=520, height=560)

    tk.Label(frame, text=selected_train[1], font=("Arial", 14, "bold"),
             bg="white", fg="#333").place(x=10, y=10)

    tk.Label(frame, text="Select Coach Class", font=("Arial", 10),
             bg="white", fg="#555").place(x=10, y=55)

    coach_var = tk.StringVar(value="Sleeper")
    coaches = ["Sleeper", "AC_3Tier", "AC_2Tier", "AC_1Tier"]

    coach_frame = tk.Frame(frame, bg="white")
    coach_frame.place(x=10, y=75, width=500, height=40)
    for c in coaches:
        tk.Radiobutton(coach_frame, text=c, variable=coach_var, value=c,
                       font=("Arial", 10), bg="white").pack(side="left", padx=8)

    fare_var = tk.StringVar(value="₹0.00")
    avail_var = tk.StringVar(value="")

    def update_fare(*args):
        fare = calculate_fare(selected_train[0], selected_from,
                              selected_to, coach_var.get())
        avail = get_available_seats(selected_train[0],
                                    coach_var.get(), selected_date)
        fare_var.set(f"₹{fare}")
        if avail > 0:
            avail_var.set(f"{avail} seats available ✅")
        else:
            avail_var.set("FULL — will be Waitlisted ⚠️")

    coach_var.trace("w", update_fare)

    tk.Label(frame, textvariable=avail_var, font=("Arial", 11),
             bg="white", fg="#0F6E56").place(x=10, y=120)

    tk.Frame(frame, bg="#EEEDFE", height=50).place(x=10, y=150, width=500)
    tk.Label(frame, text="Total Fare:", font=("Arial", 12),
             bg="#EEEDFE", fg="#534AB7").place(x=20, y=162)
    tk.Label(frame, textvariable=fare_var, font=("Arial", 16, "bold"),
             bg="#EEEDFE", fg="#3C3489").place(x=380, y=158)

    tk.Label(frame, text="Payment Method", font=("Arial", 10),
             bg="white", fg="#555").place(x=10, y=220)
    pay_var = tk.StringVar(value="UPI")
    pay_frame = tk.Frame(frame, bg="white")
    pay_frame.place(x=10, y=240, width=500, height=35)
    for p in ["UPI", "Card", "NetBanking", "Wallet"]:
        tk.Radiobutton(pay_frame, text=p, variable=pay_var, value=p,
                       font=("Arial", 10), bg="white").pack(side="left", padx=10)

    # Get station names for emails
    stations = get_stations()
    station_map_id = {s[0]: s[1] for s in stations}
    from_name = station_map_id.get(selected_from, "N/A")
    to_name = station_map_id.get(selected_to, "N/A")

    def do_book():
        success, status, booking_id, fare = book_ticket(
            current_user_id, selected_train[0],
            selected_from, selected_to,
            selected_date, coach_var.get(), pay_var.get()
        )
        if success:
            if status == "Confirmed":
                conn_temp = get_connection()
                cur_temp = conn_temp.cursor()
                cur_temp.execute("""
                    SELECT c.coach_name, s.seat_number
                    FROM Seat_Allocation sa
                    JOIN Seat s ON sa.seat_id = s.seat_id
                    JOIN Coach c ON s.coach_id = c.coach_id
                    WHERE sa.booking_id = %s
                """, (booking_id,))
                seat_info = cur_temp.fetchone()
                cur_temp.close()
                conn_temp.close()

                coach_name = seat_info[0] if seat_info else "N/A"
                seat_num = seat_info[1] if seat_info else "N/A"

                messagebox.showinfo("Booking Confirmed! ✅",
                    f"Booking ID   : #{booking_id}\n"
                    f"Train        : {selected_train[1]}\n"
                    f"Date         : {selected_date}\n"
                    f"Class        : {coach_var.get()}\n"
                    f"Coach        : {coach_name}\n"
                    f"Seat Number  : {seat_num}\n"
                    f"Fare Paid    : ₹{fare}\n"
                    f"Status       : CONFIRMED ✅")

                passenger = get_passenger_email(current_user_id)
                if passenger:
                    send_booking_confirmed_email(
                        passenger[1], passenger[0],
                        booking_id, selected_train[1],
                        from_name, to_name,
                        selected_date, coach_var.get(),
                        coach_name, seat_num, fare
                    )
            else:
                conn_temp = get_connection()
                cur_temp = conn_temp.cursor()
                cur_temp.execute("""
                    SELECT waitlist_no FROM Waitlist
                    WHERE booking_id = %s
                """, (booking_id,))
                wl_info = cur_temp.fetchone()
                cur_temp.close()
                conn_temp.close()

                wl_no = wl_info[0] if wl_info else "N/A"

                messagebox.showwarning("Waitlisted ⚠️",
                    f"Booking ID   : #{booking_id}\n"
                    f"Train        : {selected_train[1]}\n"
                    f"Date         : {selected_date}\n"
                    f"Class        : {coach_var.get()}\n"
                    f"Waitlist No  : WL/{wl_no}\n"
                    f"Fare Paid    : ₹{fare}\n"
                    f"Status       : WAITLISTED ⚠️\n"
                    f"You will be confirmed if someone cancels.")

                passenger = get_passenger_email(current_user_id)
                if passenger:
                    send_booking_waitlisted_email(
                        passenger[1], passenger[0],
                        booking_id, selected_train[1],
                        from_name, to_name,
                        selected_date, coach_var.get(),
                        wl_no, fare
                    )
            show_search()
        else:
            messagebox.showerror("Error", f"Booking failed!\n{status}")

    tk.Button(frame, text="Confirm Booking", font=("Arial", 13, "bold"),
              bg="#534AB7", fg="white", relief="flat", cursor="hand2",
              command=do_book).place(x=10, y=300, width=500, height=45)

    tk.Button(frame, text="← Back", font=("Arial", 10),
              bg="white", fg="#534AB7", relief="solid", bd=1,
              cursor="hand2", command=show_search).place(x=10, y=360,
                                                          width=120, height=33)
    update_fare()

# ════════════════════════════════════════════════════════
#  SCREEN 4 — MY BOOKINGS
# ════════════════════════════════════════════════════════
def show_my_bookings():
    clear_screen()
    header("My Bookings")

    frame = tk.Frame(root, bg="white")
    frame.place(x=20, y=70, width=560, height=650)

    bookings = get_my_bookings(current_user_id)

    if not bookings:
        tk.Label(frame, text="No bookings found!",
                 font=("Arial", 13), bg="white", fg="#888").pack(pady=30)
    else:
        canvas = tk.Canvas(frame, bg="white")
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg="white")

        scroll_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for b in bookings:
            booking_id, pname, tname, tnum, frm, to, jdate, status, fare, wl_no, coach_name, seat_number = b

            if status == "Waitlisted" and wl_no > 0:
                display_status = f"WL/{wl_no}"
            else:
                display_status = status

            card = tk.Frame(scroll_frame, bg="#f8f8ff", relief="solid", bd=1)
            card.pack(fill="x", pady=6, padx=5)

            tk.Label(card, text=f"{tname}  (#{tnum})",
                     font=("Arial", 11, "bold"), bg="#f8f8ff").grid(
                     row=0, column=0, padx=10, pady=5, sticky="w")

            color = "#0F6E56" if status == "Confirmed" else \
                    "#854F0B" if status == "Waitlisted" else "#A32D2D"
            tk.Label(card, text=display_status, font=("Arial", 10, "bold"),
                     bg="#f8f8ff", fg=color).grid(row=0, column=1, padx=10)

            tk.Label(card, text=f"{frm} → {to}  |  {jdate}  |  ₹{fare}",
                     font=("Arial", 10), bg="#f8f8ff", fg="#666").grid(
                     row=1, column=0, padx=10, sticky="w", pady=2)

            if status == "Confirmed":
                seat_info_text = f"Coach: {coach_name}  |  Seat: {seat_number}"
            elif status == "Waitlisted":
                seat_info_text = f"Position: {display_status} — Seat assigned on confirmation"
            else:
                seat_info_text = "Booking Cancelled"

            tk.Label(card, text=seat_info_text, font=("Arial", 9),
                     bg="#f8f8ff", fg="#534AB7").grid(
                     row=2, column=0, padx=10, sticky="w", pady=2)

            if status == "Confirmed":
                def cancel(bid=booking_id, tname=tname, jdate=jdate):
                    if messagebox.askyesno("Cancel Booking",
                                           "Are you sure you want to cancel?"):
                        success, refund = cancel_booking(bid, current_user_id)
                        if success:
                            messagebox.showinfo("Cancelled",
                                f"Booking cancelled!\nRefund: ₹{refund}")
                            passenger = get_passenger_email(current_user_id)
                            if passenger:
                                send_cancellation_email(
                                    passenger[1], passenger[0],
                                    bid, tname, jdate, refund
                                )
                            show_my_bookings()
                        else:
                            messagebox.showerror("Error", f"Failed: {refund}")

                tk.Button(card, text="Cancel", font=("Arial", 9),
                          bg="white", fg="#A32D2D", relief="solid", bd=1,
                          cursor="hand2", command=cancel).grid(
                          row=1, column=1, padx=10, pady=3)

            card.columnconfigure(0, weight=1)

    tk.Button(frame, text="← Back to Search", font=("Arial", 10),
              bg="white", fg="#534AB7", relief="solid", bd=1,
              cursor="hand2", command=show_search).place(x=10, y=610,
                                                          width=150, height=33)

# ════════════════════════════════════════════════════════
#  ADMIN LOGIN POPUP
# ════════════════════════════════════════════════════════
def show_admin_login():
    popup = tk.Toplevel(root)
    popup.title("Admin Login")
    popup.geometry("300x220")
    popup.resizable(False, False)
    popup.configure(bg="white")

    tk.Label(popup, text="Admin Login", font=("Arial", 14, "bold"),
             bg="white", fg="#333").place(x=90, y=20)

    tk.Label(popup, text="Username", font=("Arial", 10),
             bg="white", fg="#555").place(x=20, y=65)
    user_entry = tk.Entry(popup, font=("Arial", 11), relief="solid", bd=1)
    user_entry.place(x=20, y=85, width=260, height=33)

    tk.Label(popup, text="Password", font=("Arial", 10),
             bg="white", fg="#555").place(x=20, y=128)
    pass_entry = tk.Entry(popup, font=("Arial", 11), relief="solid",
                          bd=1, show="*")
    pass_entry.place(x=20, y=148, width=260, height=33)

    def do_admin_login():
        if user_entry.get() == "admin" and pass_entry.get() == "admin123":
            popup.destroy()
            show_admin_panel()
        else:
            messagebox.showerror("Error", "Invalid admin credentials!")

    tk.Button(popup, text="Login", font=("Arial", 11, "bold"),
              bg="#534AB7", fg="white", relief="flat", cursor="hand2",
              command=do_admin_login).place(x=20, y=188, width=260, height=35)

# ════════════════════════════════════════════════════════
#  ADMIN PANEL
# ════════════════════════════════════════════════════════
def show_admin_panel():
    clear_screen()

    tk.Frame(root, bg="#3C3489", height=55).pack(fill="x")
    tk.Label(root, text="⚙ Admin Panel", bg="#3C3489", fg="white",
             font=("Arial", 14, "bold")).place(x=0, y=12, width=600)

    tk.Button(root, text="← Logout", font=("Arial", 10),
              bg="#3C3489", fg="#CECBF6", relief="flat",
              cursor="hand2", command=show_login).place(x=490, y=15, width=100, height=28)

    tab_frame = tk.Frame(root, bg="#f0f0f0")
    tab_frame.place(x=0, y=55, width=600, height=35)

    content_frame = tk.Frame(root, bg="white")
    content_frame.place(x=0, y=90, width=600, height=630)

    tabs = ["All Bookings", "Passengers", "Revenue", "Cancel Train", "Add Train"]
    tab_btns = []

    def switch_tab(idx):
        for i, btn in enumerate(tab_btns):
            btn.config(bg="#534AB7" if i == idx else "#f0f0f0",
                       fg="white" if i == idx else "#333")
        for w in content_frame.winfo_children():
            w.destroy()
        [show_all_bookings, show_all_passengers, show_revenue,
         show_cancel_train, show_add_train][idx]()

    for i, tab in enumerate(tabs):
        btn = tk.Button(tab_frame, text=tab, font=("Arial", 9),
                        bg="#f0f0f0", fg="#333", relief="flat",
                        cursor="hand2", command=lambda i=i: switch_tab(i))
        btn.pack(side="left", fill="y", padx=1)
        tab_btns.append(btn)

    def show_all_bookings():
        bookings = admin_get_all_bookings()

        canvas = tk.Canvas(content_frame, bg="white")
        scrollbar_y = ttk.Scrollbar(content_frame, orient="vertical",
                                     command=canvas.yview)
        scrollbar_x = ttk.Scrollbar(content_frame, orient="horizontal",
                                     command=canvas.xview)
        sf = tk.Frame(canvas, bg="white")
        sf.bind("<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=sf, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar_y.set,
                         xscrollcommand=scrollbar_x.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")

        headers =    ["ID", "Passenger", "Train",  "From → To", "Date", "Class", "Status", "Fare"]
        col_widths = [4,    14,          16,       22,          10,     10,      10,       8]

        header_row = tk.Frame(sf, bg="#534AB7")
        header_row.pack(fill="x")
        for h, w in zip(headers, col_widths):
            tk.Label(header_row, text=h, font=("Arial", 9, "bold"),
                     bg="#534AB7", fg="white",
                     width=w, anchor="w").pack(side="left", padx=4, pady=6)

        for i, b in enumerate(bookings):
            bid, pname, tname, tnum, frm, to, jdate, status, fare, coach_type = b
            bg = "#f8f8ff" if i % 2 == 0 else "white"
            row = tk.Frame(sf, bg=bg)
            row.pack(fill="x", pady=1)
            color = "#0F6E56" if status == "Confirmed" else \
                    "#854F0B" if status == "Waitlisted" else "#A32D2D"
            values = [str(bid), pname, tname, f"{frm} → {to}",
                      str(jdate), coach_type, status, f"₹{fare}"]
            for val, w in zip(values, col_widths):
                tk.Label(row, text=val, font=("Arial", 9),
                         bg=bg,
                         fg=color if val == status else "#333",
                         width=w, anchor="w").pack(side="left", padx=4, pady=4)

        if not bookings:
            tk.Label(sf, text="No bookings found!", font=("Arial", 12),
                     bg="white", fg="#888").pack(pady=30)

    def show_all_passengers():
        passengers = admin_get_all_passengers()

        canvas = tk.Canvas(content_frame, bg="white")
        scrollbar_y = ttk.Scrollbar(content_frame, orient="vertical",
                                     command=canvas.yview)
        scrollbar_x = ttk.Scrollbar(content_frame, orient="horizontal",
                                     command=canvas.xview)
        sf = tk.Frame(canvas, bg="white")
        sf.bind("<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=sf, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar_y.set,
                         xscrollcommand=scrollbar_x.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")

        headers =    ["ID", "Name",  "Email",  "Phone", "Gender"]
        col_widths = [4,    15,      22,       12,      8]

        header_row = tk.Frame(sf, bg="#534AB7")
        header_row.pack(fill="x")
        for h, w in zip(headers, col_widths):
            tk.Label(header_row, text=h, font=("Arial", 9, "bold"),
                     bg="#534AB7", fg="white",
                     width=w, anchor="w").pack(side="left", padx=6, pady=6)

        for i, p in enumerate(passengers):
            pid, name, email, phone, gender = p
            bg = "#f8f8ff" if i % 2 == 0 else "white"
            row = tk.Frame(sf, bg=bg)
            row.pack(fill="x", pady=1)
            for val, w in zip([str(pid), name, email, str(phone), gender], col_widths):
                tk.Label(row, text=val, font=("Arial", 10),
                         bg=bg, fg="#333",
                         width=w, anchor="w").pack(side="left", padx=6, pady=5)

        if not passengers:
            tk.Label(sf, text="No passengers found!", font=("Arial", 12),
                     bg="white", fg="#888").pack(pady=30)

    def show_revenue():
        data = admin_get_revenue()
        total = sum(float(r[3]) for r in data)

        tk.Label(content_frame, text="Revenue Report",
                 font=("Arial", 14, "bold"), bg="white", fg="#333").pack(pady=10)

        total_frame = tk.Frame(content_frame, bg="#EEEDFE", height=50)
        total_frame.pack(fill="x", padx=20, pady=5)
        tk.Label(total_frame, text=f"Total Revenue:  ₹{round(total, 2)}",
                 font=("Arial", 13, "bold"), bg="#EEEDFE",
                 fg="#3C3489").pack(pady=12)

        for r in data:
            tname, tnum, bookings, revenue = r
            card = tk.Frame(content_frame, bg="#f8f8ff", relief="solid", bd=1)
            card.pack(fill="x", padx=20, pady=5)
            tk.Label(card, text=f"{tname} (#{tnum})",
                     font=("Arial", 11, "bold"), bg="#f8f8ff",
                     fg="#333").grid(row=0, column=0, padx=10, pady=5, sticky="w")
            tk.Label(card, text=f"Bookings: {bookings}",
                     font=("Arial", 10), bg="#f8f8ff",
                     fg="#555").grid(row=1, column=0, padx=10, sticky="w")
            tk.Label(card, text=f"₹{round(float(revenue), 2)}",
                     font=("Arial", 13, "bold"), bg="#f8f8ff",
                     fg="#0F6E56").grid(row=0, column=1, rowspan=2, padx=20)
            card.columnconfigure(0, weight=1)

    def show_cancel_train():
        tk.Label(content_frame, text="Cancel Entire Train",
                 font=("Arial", 14, "bold"), bg="white", fg="#333").place(x=20, y=20)
        tk.Label(content_frame,
                 text="Cancels ALL bookings for selected train and date (100% refund)",
                 font=("Arial", 10), bg="white", fg="#A32D2D").place(x=20, y=50)

        trains = admin_get_trains()
        train_names = [f"{t[1]} (#{t[2]})" for t in trains]
        train_map = {f"{t[1]} (#{t[2]})": t[0] for t in trains}

        tk.Label(content_frame, text="Select Train", font=("Arial", 10),
                 bg="white", fg="#555").place(x=20, y=90)
        train_var = tk.StringVar()
        ttk.Combobox(content_frame, textvariable=train_var,
                     values=train_names, font=("Arial", 11),
                     state="readonly").place(x=20, y=110, width=350, height=33)

        tk.Label(content_frame, text="Journey Date (YYYY-MM-DD)",
                 font=("Arial", 10), bg="white", fg="#555").place(x=20, y=155)
        date_entry = tk.Entry(content_frame, font=("Arial", 11), relief="solid", bd=1)
        date_entry.place(x=20, y=175, width=350, height=33)

        tk.Label(content_frame, text="Reason for Cancellation",
                 font=("Arial", 10), bg="white", fg="#555").place(x=20, y=220)
        reason_entry = tk.Entry(content_frame, font=("Arial", 11), relief="solid", bd=1)
        reason_entry.place(x=20, y=240, width=350, height=33)

        def do_cancel_train():
            train_id = train_map.get(train_var.get())
            if not train_id:
                messagebox.showerror("Error", "Please select a train!")
                return
            if not date_entry.get():
                messagebox.showerror("Error", "Please enter journey date!")
                return
            try:
                datetime.strptime(date_entry.get(), '%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Date must be in YYYY-MM-DD format!")
                return
            if not reason_entry.get():
                messagebox.showerror("Error", "Please enter reason!")
                return
            if messagebox.askyesno("Confirm",
                f"Cancel ALL bookings for {train_var.get()} on {date_entry.get()}?\n"
                f"All passengers will get 100% refund!"):
                success, msg = admin_cancel_train(
                    train_id, date_entry.get(), reason_entry.get())
                if success:
                    messagebox.showinfo("Success ✅", msg)
                else:
                    messagebox.showerror("Error", msg)

        tk.Button(content_frame, text="Cancel Entire Train",
                  font=("Arial", 12, "bold"), bg="#A32D2D", fg="white",
                  relief="flat", cursor="hand2",
                  command=do_cancel_train).place(x=20, y=300, width=350, height=42)

    def show_add_train():
        tk.Label(content_frame, text="Add New Train",
                 font=("Arial", 14, "bold"), bg="white", fg="#333").place(x=20, y=20)

        tk.Label(content_frame, text="Train Name", font=("Arial", 10),
                 bg="white", fg="#555").place(x=20, y=70)
        name_entry = tk.Entry(content_frame, font=("Arial", 11), relief="solid", bd=1)
        name_entry.place(x=20, y=90, width=350, height=33)

        tk.Label(content_frame, text="Train Number", font=("Arial", 10),
                 bg="white", fg="#555").place(x=20, y=135)
        num_entry = tk.Entry(content_frame, font=("Arial", 11), relief="solid", bd=1)
        num_entry.place(x=20, y=155, width=350, height=33)

        tk.Label(content_frame, text="Total Coaches", font=("Arial", 10),
                 bg="white", fg="#555").place(x=20, y=200)
        coaches_entry = tk.Entry(content_frame, font=("Arial", 11), relief="solid", bd=1)
        coaches_entry.place(x=20, y=220, width=350, height=33)

        tk.Label(content_frame, text="Train Type", font=("Arial", 10),
                 bg="white", fg="#555").place(x=20, y=265)
        type_var = tk.StringVar(value="Express")
        ttk.Combobox(content_frame, textvariable=type_var,
                     values=["Express", "Superfast", "Rajdhani", "Shatabdi", "Passenger"],
                     font=("Arial", 11), state="readonly").place(x=20, y=285, width=350, height=33)

        def do_add_train():
            if not name_entry.get() or not num_entry.get() or not coaches_entry.get():
                messagebox.showerror("Error", "Please fill all fields!")
                return
            try:
                coaches = int(coaches_entry.get())
                if coaches <= 0:
                    messagebox.showerror("Error", "Coaches must be a positive number!")
                    return
            except ValueError:
                messagebox.showerror("Error", "Total Coaches must be a number!")
                return
            success, msg = admin_add_train(
                name_entry.get(), num_entry.get(),
                coaches, type_var.get())
            if success:
                messagebox.showinfo("Success ✅", msg)
                name_entry.delete(0, tk.END)
                num_entry.delete(0, tk.END)
                coaches_entry.delete(0, tk.END)
            else:
                messagebox.showerror("Error", msg)

        tk.Button(content_frame, text="Add Train",
                  font=("Arial", 12, "bold"), bg="#534AB7", fg="white",
                  relief="flat", cursor="hand2",
                  command=do_add_train).place(x=20, y=340, width=350, height=42)

    switch_tab(0)

# ─── START APP ──────────────────────────────────────────
show_login()
root.mainloop()