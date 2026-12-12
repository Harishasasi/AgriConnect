package com.agriconnect.domain.repository

import com.agriconnect.domain.model.Product
import com.agriconnect.domain.model.User
import kotlinx.coroutines.flow.Flow

interface AuthRepository {
    suspend fun login(identifier: String, password: String, role: String): Result<User>
    suspend fun verifyOtp(userId: String, userType: String, otp: String): Result<User>
    suspend fun logout()
    fun getUserId(): Flow<String?>
    fun getUserRole(): Flow<String?>
}

interface ProductRepository {
    fun getProducts(forceRefresh: Boolean = false): Flow<Result<List<Product>>>
    suspend fun getProductById(id: String): Result<Product>
    suspend fun getRecommendations(lat: Double, lng: Double): Result<List<Product>>
}

interface OrderRepository {
    suspend fun placeOrder(address: String, lat: Double?, lng: Double?, notes: String?): Result<String>
}

interface CartRepository {
    // Flow based
}

interface NotificationRepository {
    // Flow based
}
