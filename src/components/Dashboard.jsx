import React, { useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend
} from "recharts";
import Calendar from "react-calendar";
import "react-calendar/dist/Calendar.css";
import "./Dashboard.css";
import EditProfileModal from "./EditProfileModal";
import ChangePasswordModal from "./ChangePasswordModal";


const DEFAULT_USER = {
  id: 2,
  name: "Deepika",
  email: "deepika@owner.com",
  role: "owner", 
};

// Hall images collection - Using reliable Unsplash images
const HALL_IMAGES = [
  "https://thearchitectsdiary.com/wp-content/uploads/2023/03/Andspaces-1.jpg",
  "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTkK_ZeEmZY4_nR2O6WI7_tvmpXuSzEpfnE7w&s",
  "https://images.unsplash.com/photo-1497366216548-37526070297c?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
  "https://content.jdmagicbox.com/comp/rajouri/s6/9999p1962.1962.231023150157.p9s6/catalogue/nasheman-marriage-hall-rajouri-banquet-halls-t2qkvn68l3.jpg",
  "https://images.unsplash.com/photo-1566073771259-6a8506099945?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
  "https://images.unsplash.com/photo-1511795409834-ef04bbd61622?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
  "https://images.unsplash.com/photo-1569008532325-5a3b5e3b6a0b?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
  "https://images.unsplash.com/photo-1540555700478-4be289fbecef?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80"
];

const INITIAL_HALLS = [
  { 
    id: 101, 
    name: "Grand Palace", 
    location: "Hyderabad", 
    capacity: 500, 
    price: 5000, 
    rating: 4.5, 
    ownerId: 2,
    image: HALL_IMAGES[0]
  },
  { 
    id: 102, 
    name: "Royal Banquet", 
    location: "Bangalore", 
    capacity: 400, 
    price: 4000, 
    rating: 4.8, 
    ownerId: 2,
    image: HALL_IMAGES[1]
  },
  { 
    id: 103, 
    name: "Elite Convention", 
    location: "Chennai", 
    capacity: 600, 
    price: 6000, 
    rating: 4.2, 
    ownerId: 1,
    image: HALL_IMAGES[2]
  },
  { 
    id: 104, 
    name: "City View Hall", 
    location: "Mumbai", 
    capacity: 300, 
    price: 3500, 
    rating: 4.0, 
    ownerId: 1,
    image: HALL_IMAGES[3]
  },
];

const INITIAL_BOOKINGS = [
  { id: 1, userId: 1, hallId: 101, hall: "Grand Palace", date: "2025-09-15", status: "Confirmed", amount: 5000 },
  { id: 2, userId: 1, hallId: 102, hall: "Royal Banquet", date: "2025-10-05", status: "Confirmed", amount: 4000 },
  { id: 3, userId: 2, hallId: 101, hall: "Grand Palace", date: "2025-11-20", status: "Cancelled", amount: 5000 },
  { id: 4, userId: 1, hallId: 103, hall: "Elite Convention", date: "2025-12-01", status: "Confirmed", amount: 6000 },
  { id: 5, userId: 1, hallId: 102, hall: "Royal Banquet", date: "2025-12-10", status: "Waiting List", amount: 4000 },
];


const formatDate = (date) => {
  const d = date instanceof Date ? date : new Date(date);
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, '0'); 
  const day = String(d.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
};

function getHallAvailability(hallName, date, bookings) {
  const formattedDate = formatDate(date);
  const bookingsOnDate = bookings.filter(b => formatDate(b.date) === formattedDate && b.hall === hallName);

  
  if (bookingsOnDate.some(b => b.status === "Confirmed")) {
    return "Booked";
  } else if (bookingsOnDate.some(b => b.status === "Waiting List")) {
    return "Waiting List"; // This is a soft hold, owner can still reject
  } else {
    return "Available";
  }
}

// ... (other utility functions remain the same) ...
function getUserBookings(bookings, userId) {
    const userBookings = userId ? bookings.filter(b => b.userId === userId) : bookings;
    return userBookings.filter(b => b.status === "Confirmed").length;
}

function getUserTotalSpent(bookings, userId) {
    const userBookings = userId ? bookings.filter(b => b.userId === userId) : bookings;
    return userBookings.filter(b => b.status === "Confirmed").reduce((s, b) => s + (b.amount || 0), 0);
}

function getFavoriteHall(bookings, userId) {
    const userBookings = bookings.filter(b => b.userId === userId && b.status === "Confirmed");
    const hallCount = {};
    userBookings.forEach(b => {
      hallCount[b.hall] = (hallCount[b.hall] || 0) + 1;
    });
    return Object.entries(hallCount).sort((a, b) => b[1] - a[1])[0]?.[0] || "-";
}

function getOwnerRevenue(bookings, ownerId) {
    const hallIds = INITIAL_HALLS.filter(h => h.ownerId === ownerId).map(h => h.id);
    const ownerBookings = bookings.filter(b => hallIds.includes(b.hallId));
    return ownerBookings.filter(b => b.status === "Confirmed").reduce((s, b) => s + (b.amount || 0), 0);
}

function getTopRatedHall() {
    return [...INITIAL_HALLS].sort((a, b) => b.rating - a.rating)[0]?.name || "N/A";
}


// --- Main Component ---

const Dashboard = ({ user: userProp, onLogout }) => {
  const [user, setUser] = useState(userProp || DEFAULT_USER);
  const [activeTab, setActiveTab] = useState("welcome");
  const [selectedDate, setSelectedDate] = useState(new Date()); 
  const [showModal, setShowModal] = useState(false);
  const [showEditProfileModal, setShowEditProfileModal] = useState(false);
  const [showChangePasswordModal, setShowChangePasswordModal] = useState(false);
  const [halls, setHalls] = useState(INITIAL_HALLS);
  const [allBookings, setAllBookings] = useState(INITIAL_BOOKINGS);

  // --- Core Functions ---

  const addHall = (event) => {
    event.preventDefault();
    const form = event.target;
    const randomImage = HALL_IMAGES[Math.floor(Math.random() * HALL_IMAGES.length)];
    const newHall = {
      id: Date.now(),
      name: form.name.value,
      location: form.location.value,
      capacity: parseInt(form.capacity.value),
      price: parseInt(form.price.value),
      rating: 0,
      ownerId: user.id,
      image: randomImage,
    };
    setHalls([...halls, newHall]);
    setShowModal(false);
    form.reset();
  };

  /**
   * MODIFIED: New bookings start with 'Waiting List' status.
   */
  const bookHall = (hall) => {
    const bookingDateFormatted = formatDate(selectedDate);

    if (getHallAvailability(hall.name, selectedDate, allBookings) === "Booked") {
        alert(`Sorry, ${hall.name} is already booked on ${bookingDateFormatted}. Please select another date.`);
        return;
    }
    
    // Set status to "Waiting List"
    const newBooking = {
      id: Date.now() + 1,
      userId: user.id,
      hallId: hall.id,
      hall: hall.name,
      date: bookingDateFormatted,
      status: "Waiting List", // <--- KEY CHANGE: New status
      amount: hall.price,
    };
    
    setAllBookings([...allBookings, newBooking]);
    
    // Admin notification (Mock)
    const owner = INITIAL_HALLS.find(h => h.id === hall.id)?.ownerId;
    alert(`📢 Booking request for ${hall.name} on ${newBooking.date} submitted. Status: WAITING LIST. (Admin/Owner ${owner} will be notified)`);
    
    setActiveTab("bookings");
  }

  const cancelBooking = (bookingId) => {
      if (window.confirm("Are you sure you want to cancel this booking?")) {
          const updatedBookings = allBookings.map(b => 
              b.id === bookingId 
                  ? { ...b, status: "Cancelled" } 
                  : b
          );
          setAllBookings(updatedBookings);
          alert("Booking cancelled successfully.");
      }
  }

  // --- NEW: Owner Approval Logic ---
  
  /**
   * NEW FUNCTION: Updates the status of a pending booking.
   * @param {number} bookingId - The ID of the booking to update.
   * @param {string} newStatus - "Confirmed" or "Rejected".
   */
  const handleOwnerApproval = (bookingId, newStatus) => {
      const booking = allBookings.find(b => b.id === bookingId);
      if (!booking || booking.status !== "Waiting List") return;

      // 1. Check for immediate conflict before confirming
      if (newStatus === "Confirmed" && getHallAvailability(booking.hall, booking.date, allBookings.filter(b => b.id !== bookingId)) === "Booked") {
          alert(`Conflict! The hall is already Confirmed for another booking on ${booking.date}. You cannot confirm this request.`);
          return;
      }
      
      const updatedBookings = allBookings.map(b => 
          b.id === bookingId 
              ? { ...b, status: newStatus } 
              : b
      );
      setAllBookings(updatedBookings);
      
      const userMessage = newStatus === "Confirmed"
          ? `🎉 Your booking for ${booking.hall} on ${booking.date} has been **CONFIRMED**!`
          : `❌ Your booking for ${booking.hall} on ${booking.date} has been **REJECTED** by the owner.`;
      
      alert(`ADMIN ACTION: Booking #${bookingId} is now ${newStatus}. (User ${booking.userId} notified: ${userMessage})`);
  };

  // --- NEW: Logout Function ---
  const handleLogout = () => {
    if (window.confirm("Are you sure you want to logout?")) {
      // Call the onLogout prop if provided, otherwise just reload the page
      if (onLogout) {
        onLogout();
      } else {
        // In a real app, this would clear authentication tokens/cookies
        window.location.href = "/login";
      }
    }
  };
  
  const downloadReceipt = (booking) => {
    const receiptContent = `
=============================================
|         CONVENTION HALL BOOKING RECEIPT   |
=============================================
| Receipt ID: ${booking.id}
| User:       ${user.name}
| Date Printed: ${new Date().toLocaleDateString()} ${new Date().toLocaleTimeString()}
---------------------------------------------
| BOOKING DETAILS
---------------------------------------------
| Hall Name:  ${booking.hall}
| Booking Date: ${booking.date}
| Status:     ${booking.status}
---------------------------------------------
| PAYMENT SUMMARY
---------------------------------------------
| Hall Price: ₹${booking.amount.toLocaleString()}
| Tax (18%):  ₹${(booking.amount * 0.18).toLocaleString(undefined, {minimumFractionDigits: 2})}
| Service Fee: ₹${(500).toLocaleString()}
---------------------------------------------
| TOTAL PAID: ₹${(booking.amount * 1.18 + 500).toLocaleString(undefined, {minimumFractionDigits: 2})}
=============================================
| THANK YOU FOR BOOKING WITH US!
=============================================
      `.trim(); 

      const filename = `Receipt_${booking.hall.replace(/\s/g, '_')}_${booking.date}.txt`;
      const blob = new Blob([receiptContent], { type: 'text/plain;charset=utf-8' });
      const link = document.createElement('a');
      link.href = URL.createObjectURL(blob);
      link.download = filename; 
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(link.href);

      alert(`Downloading receipt for ${booking.hall}...`);
  }
  
  const handleEditProfile = () => {
      setShowEditProfileModal(true);
  }

  const handleChangePassword = () => {
      setShowChangePasswordModal(true);
  }

  const handleProfileUpdate = (updatedUser) => {
      setUser(updatedUser);
  }


  // --- Filtered Data for Views ---
  const userBookings = allBookings.filter(b => b.userId === user.id);
  const ownerHalls = halls.filter(h => h.ownerId === user.id);
  
  // NEW: Filter all bookings for the halls the owner manages that are PENDING
  const ownerHallIds = ownerHalls.map(h => h.id);
  const pendingOwnerBookings = allBookings.filter(b => 
      ownerHallIds.includes(b.hallId) && b.status === "Waiting List"
  );
  
  // Chart data (remains the same)
  const spendingData = userBookings.filter(b => b.status === "Confirmed")
    .map(b => ({ name: b.hall, amount: b.amount }));

  const pieData = [
    { name: "Confirmed", value: userBookings.filter(b => b.status === "Confirmed").length },
    { name: "Cancelled", value: userBookings.filter(b => b.status === "Cancelled").length },
    { name: "Waiting List", value: userBookings.filter(b => b.status === "Waiting List").length },
  ];
  const pieColors = ["#4caf50", "#f44336", "#ffc107"];
  
  // Notifications Mock Data (UPDATED to reflect waiting list)
  const notifications = [
    { id: 1, message: "Your booking for Royal Banquet on 2025-10-05 has been confirmed.", type: "success" },
    { id: 2, message: "Grand Palace has a new discount offer!", type: "info" },
    { id: 3, message: "Your booking for Royal Banquet on 2025-12-10 is on a **Waiting List**.", type: "warning" },
    // Owner Notification Mock
    ...(user.role === 'owner' && pendingOwnerBookings.length > 0 ? 
        [{ id: 4, message: `Action Required: You have ${pendingOwnerBookings.length} pending booking requests.`, type: "danger" }] : [])
  ];


  return (
    <div className="dashboard-container">
      <aside className="sidebar">
        <h2>Convention Hall</h2>
        <ul>
          <li onClick={() => setActiveTab("welcome")} className={activeTab === "welcome" ? "active" : ""}>🏠 Welcome</li>
          <li onClick={() => setActiveTab("browse")} className={activeTab === "browse" ? "active" : ""}>🏛 Browse Halls</li>
          <li onClick={() => setActiveTab("availability")} className={activeTab === "availability" ? "active" : ""}>📅 Availability</li>
          <li onClick={() => setActiveTab("bookings")} className={activeTab === "bookings" ? "active" : ""}>📋 My Bookings</li>
          <li onClick={() => setActiveTab("profile")} className={activeTab === "profile" ? "active" : ""}>👤 Profile</li>
          <li onClick={() => setActiveTab("notifications")} className={activeTab === "notifications" ? "active" : ""}>🔔 Notifications ({notifications.length})</li>
          <li onClick={() => setActiveTab("analytics")} className={activeTab === "analytics" ? "active" : ""}>📊 Analytics</li>
          {user.role === "owner" && (
            <>
                <li onClick={() => setActiveTab("manageHalls")} className={activeTab === "manageHalls" ? "active" : ""}>⚙ Manage Halls</li>
                {/* NEW: Owner Approval Tab */}
                <li onClick={() => setActiveTab("ownerBookings")} className={activeTab === "ownerBookings" ? "active" : ""}>
                    🚨 Pending Approvals ({pendingOwnerBookings.length})
                </li>
            </>
          )}
        </ul>
        {/* NEW: Logout Button */}
        <div className="logout-container">
          <button className="logout-btn" onClick={handleLogout}>
            🚪 Logout
          </button>
        </div>
      </aside>

      <main className="dashboard-main">
        
        {/* --- Welcome Tab (unchanged) --- */}
        {activeTab === "welcome" && (
          <section className="welcome-tab">
            <div className="welcome-header">
              <h1>Welcome, {user.name} 👋</h1> 
              <p className="role-text">
                You are logged in as <strong>{user.role === "owner" ? "Hall Owner" : "User"}</strong>
              </p>
            </div>
            
            <div className="welcome-cards">
              <div className="welcome-card">
                <h3>Total Bookings</h3>
                <p>{user.role === "owner" ? allBookings.length : getUserBookings(allBookings, user.id)}</p>
              </div>
              <div className="welcome-card">
                <h3>{user.role === "owner" ? "Revenue Earned" : "Total Spent"}</h3>
                <p>₹{user.role === "owner"
                  ? getOwnerRevenue(allBookings, user.id).toLocaleString()
                  : getUserTotalSpent(allBookings, user.id).toLocaleString()}</p>
              </div>
              <div className="welcome-card">
                <h3>{user.role === "owner" ? "Top Rated Hall" : "Favorite Hall"}</h3>
                <p>{user.role === "owner"
                  ? getTopRatedHall()
                  : getFavoriteHall(allBookings, user.id)}</p>
              </div>
            </div>

            <div className="welcome-cta">
              <button onClick={() => setActiveTab("browse")}>Browse Halls 🏛</button>
            </div>
          </section>
        )}

        {/* --- Browse Halls Tab (updated with different images) --- */}
        {activeTab === "browse" && (
          <section>
            <h2>Browse Available Halls</h2>
             <p className="role-text">
                Note: **Book Now** will submit a **Waiting List** request for the date currently selected in the **Availability** tab ({formatDate(selectedDate)}).
            </p>
            <div className="hall-grid">
              {halls.map((h) => (
                <div className="hall-card" key={h.id}>
                  <img src={h.image} alt={h.name} />
                  <h3>{h.name}</h3>
                  <p><strong>Location:</strong> {h.location}</p>
                  <p><strong>Capacity:</strong> {h.capacity} guests</p>
                  <p><strong>Price/hr:</strong> ₹{h.price.toLocaleString()}</p>
                  <p><strong>Rating:</strong> ⭐ {h.rating}</p>
                  <button onClick={() => bookHall(h)}>Request for {formatDate(selectedDate)}</button> 
                  {user.role === "owner" && h.ownerId === user.id && <button>Edit</button>}
                </div>
              ))}
            </div>
            {user.role === "owner" && (
              <button className="add-hall-btn" onClick={() => setShowModal(true)}>+ Add New Hall</button>
            )}
          </section>
        )}

        {/* --- Availability Tab (unchanged) --- */}
        {activeTab === "availability" && (
          <section>
            <h2>Check Real-Time Availability</h2>
            <div className="availability-content">
              <div className="calendar-box">
                <Calendar value={selectedDate} onChange={setSelectedDate} /> 
              </div>
              <div className="availability-list">
                <h3>Availability for {formatDate(selectedDate)}</h3>
                {halls.map(h => (
                  <div key={h.id} className="availability-item">
                    <strong>{h.name}:</strong>
                    <span className={`status-tag ${getHallAvailability(h.name, selectedDate, allBookings).toLowerCase().replace(' ', '-')}`}>
                      {getHallAvailability(h.name, selectedDate, allBookings)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        {/* --- My Bookings Tab (unchanged) --- */}
        {activeTab === "bookings" && (
          <section>
            <h2>My Bookings</h2>
            {userBookings.length > 0 ? (
              <div className="booking-list">
                {userBookings.map(b => (
                  <div key={b.id} className="booking-item">
                    <div>
                        <p><strong>Hall:</strong> {b.hall}</p>
                        <p><strong>Date:</strong> {b.date}</p>
                        <p><strong>Amount:</strong> ₹{b.amount.toLocaleString()}</p>
                    </div>
                    <div>
                        <p><strong>Status:</strong> <span className={`status-tag ${b.status.toLowerCase().replace(' ', '-')}`}>{b.status}</span></p>
                        
                        {/* Only show receipt/cancel for Confirmed bookings */}
                        {b.status === "Confirmed" && (
                            <>
                                <button onClick={() => downloadReceipt(b)}>⬇ Download Receipt</button> 
                                <button className="cancel-btn" onClick={() => cancelBooking(b.id)}>Cancel Booking</button>
                            </>
                        )}
                        {b.status === "Waiting List" && (
                            <button className="cancel-btn" onClick={() => cancelBooking(b.id)}>Cancel Request</button>
                        )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p>You have no current bookings. Start by <a href="#" onClick={() => setActiveTab("browse")}>browsing halls</a>!</p>
            )}
          </section>
        )}
        
        {/* --- NEW: Owner Booking Approval Tab --- */}
        {activeTab === "ownerBookings" && user.role === "owner" && (
            <section>
                <h2>Pending Booking Approvals</h2>
                <p className="role-text">Review and manage booking requests for your halls ({ownerHalls.map(h => h.name).join(', ')}).</p>
                {pendingOwnerBookings.length > 0 ? (
                    <div className="booking-list">
                        {pendingOwnerBookings.map(b => (
                            <div key={b.id} className="booking-item pending-approval-item">
                                <div>
                                    <p><strong>Hall:</strong> {b.hall}</p>
                                    <p><strong>Date:</strong> {b.date}</p>
                                    <p><strong>Requested By:</strong> User #{b.userId}</p>
                                    <p><strong>Amount:</strong> ₹{b.amount.toLocaleString()}</p>
                                </div>
                                <div>
                                    <button 
                                        className="approve-btn" 
                                        onClick={() => handleOwnerApproval(b.id, "Confirmed")}
                                    >
                                        ✅ Approve
                                    </button>
                                    <button 
                                        className="reject-btn" 
                                        onClick={() => handleOwnerApproval(b.id, "Rejected")}
                                    >
                                        ❌ Reject
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>
                ) : (
                    <p>You have no pending booking requests at this time. 🎉</p>
                )}
            </section>
        )}

        {/* --- Profile Tab (unchanged) --- */}
        {activeTab === "profile" && (
          <section>
            <h2>My Profile</h2>
            <div className="profile-details">
              <p><strong>Name:</strong> {user.name}</p>
              <p><strong>Email:</strong> {user.email}</p>
              <p><strong>Role:</strong> {user.role === "owner" ? "Hall Owner" : "Regular User"}</p>
            </div>
            <button onClick={handleEditProfile}>Edit Profile</button> 
            <button className="change-password-btn" onClick={handleChangePassword}>Change Password</button> 
          </section>
        )}
        
        {/* ... (Notifications, Analytics, Manage Halls tabs remain the same) ... */}
        
        {activeTab === "notifications" && (
          <section>
            <h2>Notifications</h2>
            <div className="notification-list">
              {notifications.map(n => (
                <div key={n.id} className={`notification-item ${n.type}`}>
                  <p dangerouslySetInnerHTML={{ __html: n.message }}></p>
                  <span>{new Date().toLocaleTimeString()}</span>
                </div>
              ))}
              {notifications.length === 0 && <p>You have no new notifications.</p>}
            </div>
          </section>
        )}

        {activeTab === "analytics" && (
          <section>
            <h2>Analytics Summary</h2>
            <div className="chart-container">
              <div className="chart-box">
                <h3>Spending by Hall (Confirmed Bookings)</h3>
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={spendingData}>
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip formatter={(value) => `₹${value.toLocaleString()}`} />
                    <Bar dataKey="amount" fill="#4caf50" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="chart-box">
                <h3>Booking Status Distribution</h3>
                <ResponsiveContainer width="100%" height={250}>
                  <PieChart>
                    <Pie data={pieData} dataKey="value" outerRadius={80} label>
                      {pieData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={pieColors[index % pieColors.length]} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value) => value.toLocaleString()} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </section>
        )}

        {activeTab === "manageHalls" && user.role === "owner" && (
          <section>
            <h2>Manage My Halls</h2>
            <button className="add-hall-btn" onClick={() => setShowModal(true)}>+ Add New Hall</button>
            {ownerHalls.map((h) => (
              <div className="hall-card" key={h.id}>
                <img src={h.image} alt={h.name} style={{width: '100%', height: '200px', objectFit: 'cover', borderRadius: '8px 8px 0 0'}} />
                <p><strong>Hall:</strong> {h.name}</p>
                <p><strong>Location:</strong> {h.location}</p>
                <p><strong>Capacity:</strong> {h.capacity}</p>
                <p><strong>Price:</strong> ₹{h.price.toLocaleString()}</p>
                <button>Edit Details</button>
                <button>View Analytics</button>
              </div>
            ))}
          </section>
        )}

        {/* --- Add Hall Modal (unchanged) --- */}
        {showModal && (
          <div className="modal">
            <div className="modal-content">
              <h3>Add New Hall</h3>
              <form onSubmit={addHall}>
                <input name="name" placeholder="Hall Name" required />
                <input name="location" placeholder="Location" required />
                <input name="capacity" type="number" placeholder="Capacity (e.g., 500)" required />
                <input name="price" type="number" placeholder="Price/hr (e.g., 5000)" required />
                <div className="modal-buttons">
                  <button type="submit">Add Hall</button>
                  <button type="button" onClick={() => setShowModal(false)}>Cancel</button>
                </div>
              </form>
            </div>
          </div>
        )}

        {/* --- Edit Profile Modal --- */}
        <EditProfileModal 
          isOpen={showEditProfileModal}
          onClose={() => setShowEditProfileModal(false)}
          user={user}
        />

        {/* --- Change Password Modal --- */}
        <ChangePasswordModal 
          isOpen={showChangePasswordModal}
          onClose={() => setShowChangePasswordModal(false)}
          user={user}
        />

      </main>
    </div>
  );
};

export default Dashboard;