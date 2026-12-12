package com.agriconnect.domain.model

data class Order(
    val id: String,
    val status: String,
    val paymentStatus: String,
    val totalAmount: Float,
    val finalAmount: Float,
    val deliveryAddress: String,
    val createdAt: String,
)

data class Cart(
    val items: List<CartItem>,
    val subtotal: Float,
    val deliveryCharge: Float,
    val gstAmount: Float,
    val total: Float,
)

data class CartItem(
    val id: String,
    val productId: String,
    val productName: String,
    val productImage: String?,
    val farmerName: String,
    val unit: String,
    val pricePerUnit: Float,
    val quantity: Float,
    val subtotal: Float,
    val savedForLater: Boolean,
)
