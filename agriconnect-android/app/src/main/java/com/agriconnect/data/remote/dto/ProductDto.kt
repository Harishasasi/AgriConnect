package com.agriconnect.data.remote.dto

import com.google.gson.annotations.SerializedName

// ─── Category ─────────────────────────────────────────────────────────────
data class CategoryDto(
    val id: Int,
    val name: String,
    val icon: String?,
    val slug: String,
    @SerializedName("product_count") val productCount: Int = 0,
)

// ─── Farmer mini-profile ──────────────────────────────────────────────────
data class FarmerMiniDto(
    val id: String,
    val name: String,
    @SerializedName("farm_name") val farmName: String?,
    val village: String?,
    val district: String?,
    @SerializedName("profile_image") val profileImage: String?,
    @SerializedName("avg_rating") val avgRating: Float?,
)

// ─── Product ──────────────────────────────────────────────────────────────
data class ProductDto(
    val id: String,
    val name: String,
    val description: String?,
    @SerializedName("image_url") val imageUrl: String?,
    @SerializedName("is_organic") val isOrganic: Boolean,
    val quantity: Float,
    val unit: String,
    @SerializedName("price_per_unit") val pricePerUnit: Float,
    @SerializedName("stock_available") val stockAvailable: Float,
    @SerializedName("harvest_date") val harvestDate: String?,
    @SerializedName("expiry_date") val expiryDate: String?,
    @SerializedName("delivery_radius_km") val deliveryRadiusKm: Int,
    @SerializedName("is_active") val isActive: Boolean,
    @SerializedName("is_approved") val isApproved: Boolean,
    val category: CategoryDto?,
    val farmer: FarmerMiniDto?,
    @SerializedName("distance_km") val distanceKm: Float?,
    @SerializedName("avg_rating") val avgRating: Float = 0f,
    @SerializedName("review_count") val reviewCount: Int = 0,
    @SerializedName("created_at") val createdAt: String,
)

data class ProductListDto(
    val items: List<ProductDto>,
    val total: Int,
    val page: Int,
    @SerializedName("page_size") val pageSize: Int,
    @SerializedName("total_pages") val totalPages: Int,
)

// ─── Review ───────────────────────────────────────────────────────────────
data class ReviewDto(
    val id: String,
    @SerializedName("customer_name") val customerName: String,
    val rating: Int,
    @SerializedName("review_text") val reviewText: String?,
    @SerializedName("created_at") val createdAt: String,
)

data class RatingSummaryDto(
    @SerializedName("avg_rating") val avgRating: Float,
    @SerializedName("total_reviews") val totalReviews: Int,
    val distribution: Map<String, Int>,   // "5": 40, "4": 30, etc.
    val reviews: List<ReviewDto>,
)
