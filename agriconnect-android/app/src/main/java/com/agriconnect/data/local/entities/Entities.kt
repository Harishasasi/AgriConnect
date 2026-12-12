package com.agriconnect.data.local.entities

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "products")
data class ProductEntity(
    @PrimaryKey val id: String,
    val name: String,
    val description: String?,
    val imageUrl: String?,
    val isOrganic: Boolean,
    val unit: String,
    val pricePerUnit: Float,
    val stockAvailable: Float,
    val categoryName: String?,
    val farmerName: String?,
    val farmerVillage: String?,
    val avgRating: Float,
    val isActive: Boolean,
    val cachedAt: Long = System.currentTimeMillis(),
)

@Entity(tableName = "cart_items")
data class CartEntity(
    @PrimaryKey val id: String,
    val productId: String,
    val productName: String,
    val productImage: String?,
    val farmerName: String,
    val unit: String,
    val pricePerUnit: Float,
    val quantity: Float,
    val savedForLater: Boolean,
)

@Entity(tableName = "notifications")
data class NotificationEntity(
    @PrimaryKey val id: String,
    val title: String,
    val message: String,
    val type: String,
    val isRead: Boolean,
    val createdAt: String,
)
