# API DOCUMENTATION

## Base URL
```
Development: http://localhost:8000/api/v1
Production: https://api.evara.com/api/v1
```

## Authentication

All authenticated endpoints require a Bearer token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

## Endpoints

### Authentication

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123",
  "name": "John Doe",
  "phone": "+8801234567890",
  "role": "user"  // or "organizer"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}

Response:
{
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "name": "John Doe",
    "role": "user"
  },
  "access_token": "jwt_token",
  "refresh_token": "refresh_token",
  "expires_in": 1800
}
```

#### Get Current User
```http
GET /auth/me
Authorization: Bearer <token>
```

#### Update Profile
```http
PUT /auth/profile
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Updated Name",
  "phone": "+8801234567890",
  "bio": "Short bio"
}
```

---

### Events

#### Create Event
```http
POST /events
Authorization: Bearer <token>
Content-Type: multipart/form-data

FormData:
- title: "Music Concert 2024"
- description: "Amazing live music event"
- event_type: "Music"
- date_time: "2024-12-25T18:00:00Z"
- location: "Dhaka Stadium"
- price: 500
- capacity: 1000
- file: <image_file> (optional)
```

#### Get All Events
```http
GET /events?event_type=Music&is_free=false&limit=20&offset=0
```

Query Parameters:
- `event_type`: Filter by category
- `is_free`: true/false
- `price_min`: Minimum price
- `price_max`: Maximum price
- `search`: Search in title/description
- `limit`: Results per page (1-100)
- `offset`: Pagination offset

#### Get Trending Events
```http
GET /events/trending?limit=10
```

#### Get Nearby Events
```http
GET /events/nearby?lat=23.8103&lng=90.4125&radius=10&limit=10
```

#### Get Event by ID
```http
GET /events/{event_id}
```

#### Update Event
```http
PUT /events/{event_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Updated Title",
  "description": "Updated description",
  "price": 600
}
```

#### Delete Event
```http
DELETE /events/{event_id}
Authorization: Bearer <token>
```

#### Save Event (Wishlist)
```http
POST /events/{event_id}/save
Authorization: Bearer <token>
```

#### Unsave Event
```http
DELETE /events/{event_id}/save
Authorization: Bearer <token>
```

#### Get My Events (Organizer)
```http
GET /events/organizer/my-events?status=published
Authorization: Bearer <token>
```

---

### Tickets

#### Purchase Ticket
```http
POST /tickets/purchase
Authorization: Bearer <token>
Content-Type: application/json

{
  "event_id": "uuid",
  "ticket_type": "Standard",  // Free, Standard, VIP
  "quantity": 2,
  "payment_method": "bKash",
  "attendee_name": "John Doe",
  "attendee_email": "john@example.com",
  "attendee_phone": "+8801234567890"
}
```

#### Get My Tickets
```http
GET /tickets/my-tickets
Authorization: Bearer <token>
```

#### Get Ticket by ID
```http
GET /tickets/{ticket_id}
Authorization: Bearer <token>
```

#### Get Ticket QR Code
```http
GET /tickets/{ticket_id}/qr
Authorization: Bearer <token>
Accept: image/png
```

#### Check-in Ticket (Organizer)
```http
POST /tickets/{ticket_id}/check-in
Authorization: Bearer <token>
```

#### Verify QR Code (Organizer)
```http
POST /tickets/verify-qr
Authorization: Bearer <token>
Content-Type: application/json

{
  "qr_code": "EVT123456789ABC"
}
```

#### Get Event Tickets (Organizer)
```http
GET /tickets/event/{event_id}
Authorization: Bearer <token>
```

---

### Payments

#### Create Payment
```http
POST /payments/create
Authorization: Bearer <token>
Content-Type: application/json

{
  "payment_method": "bKash",
  "amount": 1000,
  "ticket_id": "TKT123456",
  "event_id": "uuid",
  "phone_number": "+8801234567890"  // For Nagad
}
```

#### Get Payment
```http
GET /payments/{payment_id}
Authorization: Bearer <token>
```

#### Get My Payments
```http
GET /payments/user/my-payments
Authorization: Bearer <token>
```

#### Refund Payment (Admin)
```http
POST /payments/{payment_id}/refund
Authorization: Bearer <token>
```

---

## Response Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 500 | Internal Server Error |

## Error Response Format

```json
{
  "detail": "Error message here",
  "success": false
}
```

## Success Response Format

```json
{
  "data": { ... },
  "message": "Success message",
  "success": true
}
```

## Rate Limiting

- 100 requests per minute per IP
- 1000 requests per hour per user

## Payment Gateway Integration

### bKash Flow

1. Create payment → Get bKash payment URL
2. Redirect user to bKash URL
3. User completes payment
4. Callback to `/payments/callback/bkash/{payment_id}`
5. Update payment status

### Nagad Flow

1. Create payment with phone number
2. User receives payment request on phone
3. User enters Nagad PIN
4. Payment completed
5. Query payment status

### Rocket Flow

Similar to bKash with redirect-based payment.

## Webhooks

Configure webhooks in Supabase for:
- New user registration
- Payment completed
- Ticket purchased
- Event created

## Testing

Use the interactive API docs:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
