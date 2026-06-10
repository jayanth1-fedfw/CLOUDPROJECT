export const sampleEvents = {
  "order.created": {
    eventType: "order.created",
    source: "frontend.checkout",
    tenantId: "tenant-alpha",
    payload: {
      orderId: "ORD-1001",
      customerId: "CUS-88",
      amount: 2499,
      currency: "INR"
    }
  },
  "payment.completed": {
    eventType: "payment.completed",
    source: "frontend.payment",
    tenantId: "tenant-alpha",
    payload: {
      paymentId: "PAY-8891",
      orderId: "ORD-1001",
      status: "SUCCESS",
      amount: 2499
    }
  },
  "inventory.low": {
    eventType: "inventory.low",
    source: "frontend.inventory",
    tenantId: "tenant-alpha",
    payload: {
      sku: "SKU-LAPTOP-BAG",
      remaining: 3,
      threshold: 5
    }
  },
  "notification.requested": {
    eventType: "notification.requested",
    source: "frontend.notifications",
    tenantId: "tenant-alpha",
    payload: {
      channel: "email",
      recipient: "student@example.com",
      template: "ORDER_CONFIRMED"
    }
  }
};
