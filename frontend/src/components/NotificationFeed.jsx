import React from "react";

export default function NotificationFeed({ notifications, onMarkRead, onMarkAllRead }) {
  return (
    <div className="card">
      <div className="card-header">
        <div>
          <h3>Notifications & Alerts</h3>
          <p className="muted">Real-time workflow updates</p>
        </div>
        <button type="button" className="btn-secondary-sm" onClick={onMarkAllRead}>
          Mark all read
        </button>
      </div>

      <div className="notification-list">
        {notifications.length === 0 ? (
          <p className="muted">No notifications yet.</p>
        ) : (
          notifications.map((n) => (
            <div
              key={n.id}
              className={`notification-item ${n.category} ${n.is_read ? "read" : "unread"}`}
              onClick={() => !n.is_read && onMarkRead(n.id)}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => e.key === "Enter" && !n.is_read && onMarkRead(n.id)}
            >
              <div className="notification-top">
                <strong>{n.title}</strong>
                {!n.is_read && <span className="unread-dot" />}
              </div>
              <p>{n.message}</p>
              <span className="timestamp">{new Date(n.created_at).toLocaleString()}</span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
