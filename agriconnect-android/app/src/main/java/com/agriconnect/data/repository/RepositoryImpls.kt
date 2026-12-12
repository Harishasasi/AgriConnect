package com.agriconnect.data.repository

import com.agriconnect.domain.model.Product
import com.agriconnect.domain.model.User
import com.agriconnect.domain.repository.*
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.emptyFlow

class AuthRepositoryImpl : AuthRepository {
    override suspend fun login(identifier: String, password: String, role: String): Result<User> {
        return Result.failure(NotImplementedError("Stub"))
    }
    override suspend fun verifyOtp(userId: String, userType: String, otp: String): Result<User> {
        return Result.failure(NotImplementedError("Stub"))
    }
    override suspend fun logout() {}
    override fun getUserId(): Flow<String?> = emptyFlow()
    override fun getUserRole(): Flow<String?> = emptyFlow()
}

class ProductRepositoryImpl : ProductRepository {
    override fun getProducts(forceRefresh: Boolean): Flow<Result<List<Product>>> = emptyFlow()
    override suspend fun getProductById(id: String): Result<Product> = Result.failure(NotImplementedError("Stub"))
    override suspend fun getRecommendations(lat: Double, lng: Double): Result<List<Product>> = Result.failure(NotImplementedError("Stub"))
}

class OrderRepositoryImpl : OrderRepository {
    override suspend fun placeOrder(address: String, lat: Double?, lng: Double?, notes: String?): Result<String> {
        return Result.failure(NotImplementedError("Stub"))
    }
}

class CartRepositoryImpl : CartRepository {}

class NotificationRepositoryImpl : NotificationRepository {}
