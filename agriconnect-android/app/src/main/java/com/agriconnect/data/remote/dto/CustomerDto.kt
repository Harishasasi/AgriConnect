package com.agriconnect.data.remote.dto

data class PreOrderCreateRequest(
    val product_id: String,
    val quantity: Float
)

data class PreOrderResponseDto(
    val id: String,
    val product_id: String,
    val product_name: String,
    val quantity: Float,
    val status: String,
    val expected_harvest_date: String?,
    val created_at: String
)
