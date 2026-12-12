package com.agriconnect.domain.model

data class User(
    val id: String,
    val name: String,
    val email: String,
    val role: String,
    val isApproved: Boolean,
    val profileImage: String?,
)
