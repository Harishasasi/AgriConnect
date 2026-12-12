package com.agriconnect.domain.model

data class Product(
    val id: String,
    val name: String,
    val description: String?,
    val imageUrl: String?,
    val isOrganic: Boolean,
    val quantity: Float,
    val unit: String,
    val pricePerUnit: Float,
    val stockAvailable: Float,
    val categoryName: String?,
    val farmerName: String?,
    val farmerVillage: String?,
    val distanceKm: Float?,
    val avgRating: Float,
    val reviewCount: Int,
    val isActive: Boolean,
)
