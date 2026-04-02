document.addEventListener('DOMContentLoaded', () => {
    // ---- Seat Selection Logic ----
    const seatsGrid = document.getElementById('seatsGrid');
    if (seatsGrid) {
        initSeatSelection();
    }
});

function initSeatSelection() {
    const seatsGrid = document.getElementById('seatsGrid');
    const rows = 6;
    const cols = 10;
    
    const showId = document.getElementById('showId').value;
    const ticketPrice = parseFloat(document.getElementById('ticketPrice').value);
    const bookedSeatsData = document.getElementById('bookedSeatsData').value;
    const bookedSeats = bookedSeatsData ? bookedSeatsData.split(',') : [];
    
    let selectedSeats = [];
    
    // Generate Seats
    const rowLabels = ['A', 'B', 'C', 'D', 'E', 'F'];
    
    for (let i = 0; i < rows; i++) {
        const rowDiv = document.createElement('div');
        rowDiv.className = 'seat-row';
        
        const label = document.createElement('div');
        label.className = 'row-label';
        label.textContent = rowLabels[i];
        rowDiv.appendChild(label);
        
        for (let j = 1; j <= cols; j++) {
            const seatId = `${rowLabels[i]}${j}`;
            const seat = document.createElement('div');
            seat.className = 'seat';
            
            // Add slight margin in the middle to create an aisle
            if (j === 5) {
                seat.style.marginRight = '2rem';
            }
            
            if (bookedSeats.includes(seatId)) {
                seat.classList.add('booked');
            } else {
                seat.addEventListener('click', () => {
                    seat.classList.toggle('selected');
                    if (seat.classList.contains('selected')) {
                        selectedSeats.push(seatId);
                    } else {
                        selectedSeats = selectedSeats.filter(s => s !== seatId);
                    }
                    updateSummary();
                });
            }
            
            seat.textContent = seatId;
            rowDiv.appendChild(seat);
        }
        seatsGrid.appendChild(rowDiv);
    }
    
    function updateSummary() {
        const selectedList = document.getElementById('selectedSeatsList');
        const totalPriceEl = document.getElementById('totalPrice');
        const checkoutBtn = document.getElementById('checkoutBtn');
        const modalTotal = document.getElementById('modalTotal');
        
        if (selectedSeats.length > 0) {
            selectedList.textContent = selectedSeats.join(', ');
            const total = (selectedSeats.length * ticketPrice).toFixed(2);
            totalPriceEl.textContent = total;
            modalTotal.textContent = total;
            checkoutBtn.disabled = false;
        } else {
            selectedList.textContent = 'None';
            totalPriceEl.textContent = '0.00';
            checkoutBtn.disabled = true;
        }
    }
    
    // ---- Payment Simulation Modal ----
    const checkoutBtn = document.getElementById('checkoutBtn');
    const paymentModal = document.getElementById('paymentModal');
    const cancelModal = document.getElementById('cancelPaymentBtn');
    const confirmPaymentBtn = document.getElementById('confirmPaymentBtn');
    
    checkoutBtn.addEventListener('click', () => {
        paymentModal.classList.add('active');
    });
    
    cancelModal.addEventListener('click', () => {
        paymentModal.classList.remove('active');
    });
    
    // Basic formatting for card number
    document.getElementById('cardNumber')?.addEventListener('input', function (e) {
        let val = e.target.value.replace(/\s+/g, '').replace(/[^0-9]/gi, '');
        let formatted = '';
        for (let i = 0; i < val.length; i++) {
            if (i > 0 && i % 4 === 0) formatted += ' ';
            formatted += val[i];
        }
        e.target.value = formatted;
    });

    // Formatting for expiry
    document.getElementById('cardExpiry')?.addEventListener('input', function (e) {
        let val = e.target.value.replace(/\D/g, '');
        if (val.length >= 2) {
            val = val.substring(0, 2) + '/' + val.substring(2, 4);
        }
        e.target.value = val;
    });
    
    confirmPaymentBtn.addEventListener('click', () => {
        // Validate dummy data lightly
        const cNum = document.getElementById('cardNumber').value.replace(/\s+/g,'');
        if (cNum.length < 16) {
            alert('Please enter a valid 16-digit card number for simulation.');
            return;
        }
        
        confirmPaymentBtn.textContent = 'Processing...';
        confirmPaymentBtn.disabled = true;
        
        // Setup payload
        const payload = {
            show_id: parseInt(showId),
            seats: selectedSeats
        };
        
        // Simulate network delay
        setTimeout(() => {
            fetch('/book', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    window.location.href = '/ticket/' + data.booking_id;
                } else {
                    alert('Booking failed: ' + data.message);
                    paymentModal.classList.remove('active');
                    confirmPaymentBtn.textContent = 'Pay $' + (selectedSeats.length * ticketPrice).toFixed(2);
                    confirmPaymentBtn.disabled = false;
                }
            })
            .catch(err => {
                alert('An error occurred. Please try again.');
                console.error(err);
                confirmPaymentBtn.textContent = 'Pay $' + (selectedSeats.length * ticketPrice).toFixed(2);
                confirmPaymentBtn.disabled = false;
            });
        }, 1500);
    });
}
