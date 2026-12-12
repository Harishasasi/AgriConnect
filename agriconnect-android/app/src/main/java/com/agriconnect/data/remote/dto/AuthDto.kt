package com.agriconnect.data.remote.dto

data class FarmerRegisterRequest(
    val name: String,
    val mobile: String,
    val email: String,
    val password: String,
    val confirm_password: String,
    val farm_name: String? = null,
    val farm_address: String? = null,
    val village: String? = null,
    val district: String? = null,
    val state: String? = null,
    val pincode: String? = null,
    val latitude: Double? = null,
    val longitude: Double? = null,
    val aadhaar_number: String? = null,
    val bank_account: String? = null,
    val ifsc_code: String? = null,
    val upi_id: String? = null
)

data class CustomerRegisterRequest(
    val name: String,
    val phone: String,
    val email: String,
    val password: String,
    val confirm_password: String,
    val address: String? = null,
    val pincode: String? = null,
    val latitude: Double? = null,
    val longitude: Double? = null
)

data class RegisterResponse(
    val user_id: String,
    val message: String
)

data class OTPVerifyRequest(
    val user_id: String,
    val user_type: String,
    val otp: String
)

data class LoginRequest(
    val identifier: String,
    val password: String,
    val role: String
)

data class ForgotPasswordRequest(
    val mobile: String,
    val role: String
)

data class ResetPasswordRequest(
    val mobile: String,
    val role: String,
    val otp: String,
    val new_password: String,
    val confirm_password: String
)

data class ResendOTPRequest(
    val user_id: String,
    val user_type: String
)

data class UserInfo(
    val id: String,
    val name: String,
    val email: String,
    val role: String,
    val is_approved: Boolean?,
    val profile_image: String?
)

data class TokenResponse(
    val access_token: String,
    val token_type: String,
    val user: UserInfo
)

data class MessageResponse(
    val message: String
)

data class FcmTokenRequest(
    val fcm_token: String
)
