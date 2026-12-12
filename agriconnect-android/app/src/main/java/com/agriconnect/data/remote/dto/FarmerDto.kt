package com.agriconnect.data.remote.dto

data class FarmerProfileDto(
    val id: String,
    val name: String?,
    val email: String?,
    val mobile: String?,
    val farm_name: String?,
    val farm_address: String?,
    val village: String?,
    val district: String?,
    val state: String?,
    val pincode: String?,
    val profile_image: String?,
    val is_approved: Boolean = false
)

data class CustomerProfileDto(
    val id: String,
    val name: String?,
    val email: String?,
    val mobile: String?,
    val address: String?,
    val pincode: String?,
    val latitude: Double?,
    val longitude: Double?,
    val profile_image: String?
)

data class ProductListResponse(
    val items: List<ProductDto>,
    val total: Int,
    val page: Int,
    val page_size: Int,
    val total_pages: Int
)

data class DashboardStatsDto(
    val total_products: Int,
    val active_orders: Int,
    val pending_orders: Int,
    val today_earnings: Double,
    val monthly_earnings: Double
)

data class FarmerOrderDto(
    val order_item_id: String,
    val order_id: String,
    val product_name: String,
    val quantity: Float,
    val unit: String,
    val subtotal: Double,
    val status: String,
    val date: String
)

data class FarmerOrderUpdateStatusDto(
    val status: String
)

data class DailyEarningItemDto(
    val date: String,
    val amount: Double
)

data class EarningsDailyDto(
    val days: Int,
    val earnings: List<DailyEarningItemDto>,
    val total: Double
)

data class MonthlyEarningItemDto(
    val month: String,
    val amount: Double
)

data class EarningsMonthlyDto(
    val months: Int,
    val earnings: List<MonthlyEarningItemDto>,
    val total: Double
)
