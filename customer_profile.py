import os
from PyQt6 import QtWidgets, uic, QtGui
import database

# Loyalty tier thresholds (points)
TIERS = [
    (0,    'Bronze',   '#cd7f32'),
    (500,  'Silver',   '#95a5a6'),
    (1500, 'Gold',     '#f39c12'),
    (3000, 'Platinum', '#2980b9'),
]

POINTS_PER_PESO = 1       # 1 point per ₱1 spent
POINTS_REDEEM_RATE = 100  # 100 points = ₱10


def get_tier(points):
    """Returns (tier_name, color, next_tier_points)."""
    current = TIERS[0]
    for threshold, name, color in TIERS:
        if points >= threshold:
            current = (threshold, name, color)
    idx = next((i for i, t in enumerate(TIERS) if t[0] == current[0]), 0)
    if idx < len(TIERS) - 1:
        next_threshold = TIERS[idx + 1][0]
        next_name = TIERS[idx + 1][1]
    else:
        next_threshold = None
        next_name = "Max Tier"
    return current[1], current[2], next_threshold, next_name


class CustomerProfileWindow(QtWidgets.QMainWindow):
    def __init__(self, customer):
        super().__init__()
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "customer_profile.ui")
        uic.loadUi(ui_path, self)

        self.customer = customer
        self.setWindowTitle(f"Customer Profile — {customer['name']}")

        self.btnRedeem.clicked.connect(self.redeem_points)

        self.load_profile()
        self.load_history()
        self.load_loyalty_log()

    def load_profile(self):
        """Load customer header info."""
        c = database.fetch_customer_full(self.customer['id'])
        if not c:
            return
        self.customer = c
        points = c.get('loyalty_points', 0) or 0
        total_spent = float(c.get('total_spent', 0) or 0)
        member_since = str(c.get('member_since', '---'))

        tier_name, tier_color, next_threshold, next_name = get_tier(points)

        self.lblName.setText(f"👤 {c['name']}")
        self.lblPoints.setText(f"⭐ {points} pts")
        self.lblTotalSpent.setText(f"💰 Total Spent: ₱{total_spent:.2f}")
        self.lblMemberSince.setText(f"📅 Member Since: {member_since}")
        self.lblTier.setText(f"🏆 Tier: {tier_name}")
        self.lblTier.setStyleSheet(f"font-weight: bold; color: {tier_color};")
        self.lblPointsBalance.setText(f"Current Balance: {points} pts")
        self.spinRedeem.setMaximum(points)

        # Progress bar to next tier
        if next_threshold:
            prev_threshold = [t[0] for t in TIERS if t[0] <= points][-1]
            progress = int(((points - prev_threshold) / (next_threshold - prev_threshold)) * 100)
            self.progressTier.setValue(progress)
            self.lblNextTier.setText(
                f"Next: {next_name} at {next_threshold} pts  ({next_threshold - points} pts to go)"
            )
        else:
            self.progressTier.setValue(100)
            self.lblNextTier.setText("🏆 Maximum tier reached!")

    def load_history(self):
        """Load booking history tab."""
        records = database.fetch_customer_bookings_full(self.customer['id'])
        self.tableHistory.setRowCount(len(records))
        for i, r in enumerate(records):
            self.tableHistory.setItem(i, 0, QtWidgets.QTableWidgetItem(str(r['ticket_id'])))
            self.tableHistory.setItem(i, 1, QtWidgets.QTableWidgetItem(r['movie_title']))
            self.tableHistory.setItem(i, 2, QtWidgets.QTableWidgetItem(str(r['show_time'])))
            self.tableHistory.setItem(i, 3, QtWidgets.QTableWidgetItem(r['seat_number']))
            self.tableHistory.setItem(i, 4, QtWidgets.QTableWidgetItem(f"₱{r['price']}"))
            self.tableHistory.setItem(i, 5, QtWidgets.QTableWidgetItem(r.get('payment_method', 'Cash')))
            self.tableHistory.setItem(i, 6, QtWidgets.QTableWidgetItem(str(r.get('booked_at', ''))))
        self.tableHistory.horizontalHeader().setStretchLastSection(True)

    def load_loyalty_log(self):
        """Load loyalty points log."""
        logs = database.fetch_loyalty_log(self.customer['id'])
        self.tableLoyalty.setRowCount(len(logs))
        for i, l in enumerate(logs):
            pts = l['points']
            pts_item = QtWidgets.QTableWidgetItem(f"+{pts}" if pts > 0 else str(pts))
            pts_item.setForeground(
                QtGui.QColor("#27ae60") if pts > 0 else QtGui.QColor("#e74c3c")
            )
            self.tableLoyalty.setItem(i, 0, pts_item)
            self.tableLoyalty.setItem(i, 1, QtWidgets.QTableWidgetItem(l['reason'] or ''))
            self.tableLoyalty.setItem(i, 2, QtWidgets.QTableWidgetItem(str(l['created_at'])))
        self.tableLoyalty.horizontalHeader().setStretchLastSection(True)

    def redeem_points(self):
        """Redeem loyalty points for discount."""
        points_to_redeem = self.spinRedeem.value()
        if points_to_redeem <= 0:
            QtWidgets.QMessageBox.warning(self, "Error", "Enter points to redeem!")
            return
        if points_to_redeem % POINTS_REDEEM_RATE != 0:
            QtWidgets.QMessageBox.warning(
                self, "Invalid Amount",
                f"Points must be in multiples of {POINTS_REDEEM_RATE}.\n"
                f"(e.g. 100, 200, 300...)"
            )
            return

        peso_value = (points_to_redeem / POINTS_REDEEM_RATE) * 10
        confirm = QtWidgets.QMessageBox.question(
            self, "Confirm Redemption",
            f"Redeem {points_to_redeem} points for ₱{peso_value:.2f} discount?"
        )
        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            success = database.redeem_loyalty_points(self.customer['id'], points_to_redeem)
            if success:
                QtWidgets.QMessageBox.information(
                    self, "Redeemed!",
                    f"✅ {points_to_redeem} points redeemed!\n"
                    f"₱{peso_value:.2f} discount applied to next booking."
                )
                self.load_profile()
                self.load_loyalty_log()
            else:
                QtWidgets.QMessageBox.warning(self, "Error", "Failed to redeem points.")