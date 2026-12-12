package com.agriconnect.data.remote.dto

import com.google.gson.annotations.SerializedName

// ─── Cart ─────────────────────────────────────────────────────────────────
data class CartAddRequest(
    @SerializedName("product_id") val productId: String,
    val quantity: Float,
)

data class CartUpdateRequest(
    val quantity: Float,
)

data class CartItemDto(
    val id: String,
    @SerializedName("product_id") val productId: String,
    @SerializedName("product_name") val productName: String,
    @SerializedName("product_image") val productImage: String?,
    @SerializedName("farmer_name") val farmerName: String,
    val unit: String,
    @SerializedName("price_per_unit") val pricePerUnit: Float,
    val quantity: Float,
    val subtotal: Float,
    @SerializedName("saved_for_later") val savedForLater: Boolean,
    @SerializedName("stock_available") val stockAvailable: Float,
)

data class CartResponseDto(
    val items: List<CartItemDto>,
    @SerializedName("saved_items") val savedItems: List<CartItemDto>,
    val subtotal: Float,
    @SerializedName("delivery_charge") val deliveryCharge: Float,
    @SerializedName("gst_amount") val gstAmount: Float,
    val total: Float,
)

// ─── Order ────────────────────────────────────────────────────────────────
data class OrderCreateRequest(
    @SerializedName("delivery_address") val deliveryAddress: String,
    @SerializedName("delivery_latitude") val deliveryLatitude: Double?,
    @SerializedName("delivery_longitude") val deliveryLongitude: Double?,
    val notes: String? = null,
)

data class OrderItemDto(
    val id: String,
    @SerializedName("product_id") val productId: String,
    @SerializedName("product_name") val productName: String,
    @SerializedName("product_image") val productImage: String?,
    @SerializedName("farmer_name") val farmerName: String,
    val quantity: Float,
    val unit: String,
    @SerializedName("unit_price") val unitPrice: Float,
    val subtotal: Float,
)

data class DeliveryInfoDto(
    @SerializedName("partner_name") val partnerName: String?,
    @SerializedName("partner_phone") val partnerPhone: String?,
    @SerializedName("vehicle_number") val vehicleNumber: String?,
    val status: String,
    @SerializedName("estimated_delivery_time") val estimatedDeliveryTime: String?,
)

data class OrderDto(
    val id: String,
    val status: String,
    @SerializedName("payment_status") val paymentStatus: String,
    @SerializedName("total_amount") val totalAmount: Float,
    @SerializedName("delivery_charge") val deliveryCharge: Float,
    @SerializedName("gst_amount") val gstAmount: Float,
    @SerializedName("final_amount") val finalAmount: Float,
    @SerializedName("delivery_address") val deliveryAddress: String,
    val notes: String?,
    val items: List<OrderItemDto>,
    @SerializedName("delivery_assignment") val deliveryAssignment: DeliveryInfoDto?,
    @SerializedName("created_at") val createdAt: String,
    @SerializedName("updated_at") val updatedAt: String,
)

data class RazorpayOrderDto(
    @SerializedName("order_id") val orderId: String,
    @SerializedName("razorpay_order_id") val razorpayOrderId: String,
    @SerializedName("amount_paise") val amountPaise: Int,
    val currency: String,
    @SerializedName("key_id") val keyId: String,
    val prefill: Map<String, String>,
)



data class PreOrderDto(
    val id: String,
    @SerializedName("product_id") val productId: String,
    @SerializedName("product_name") val productName: String,
    val quantity: Float,
    val status: String,
    @SerializedName("expected_harvest_date") val expectedHarvestDate: String?,
    @SerializedName("created_at") val createdAt: String,
)

// ─── Payment verification ─────────────────────────────────────────────────
data class PaymentVerifyRequest(
    @SerializedName("razorpay_order_id") val razorpayOrderId: String,
    @SerializedName("razorpay_payment_id") val razorpayPaymentId: String,
    @SerializedName("razorpay_signature") val razorpaySignature: String,
)

data class PaymentVerifyResponse(
    val success: Boolean,
    @SerializedName("order_id") val orderId: String,
)
