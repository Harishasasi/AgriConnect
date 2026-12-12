package com.agriconnect.domain.usecase

import com.agriconnect.domain.model.Product
import com.agriconnect.domain.model.User
import com.agriconnect.domain.repository.AuthRepository
import com.agriconnect.domain.repository.OrderRepository
import com.agriconnect.domain.repository.ProductRepository
import kotlinx.coroutines.flow.Flow
import javax.inject.Inject

class LoginUseCase @Inject constructor(
    private val authRepository: AuthRepository
) {
    suspend operator fun invoke(identifier: String, password: String, role: String): Result<User> {
        return authRepository.login(identifier, password, role)
    }
}

class GetProductsUseCase @Inject constructor(
    private val productRepository: ProductRepository
) {
    operator fun invoke(forceRefresh: Boolean = false): Flow<Result<List<Product>>> {
        return productRepository.getProducts(forceRefresh)
    }
}

class PlaceOrderUseCase @Inject constructor(
    private val orderRepository: OrderRepository
) {
    suspend operator fun invoke(address: String, lat: Double?, lng: Double?, notes: String?): Result<String> {
        return orderRepository.placeOrder(address, lat, lng, notes)
    }
}

class GetRecommendationsUseCase @Inject constructor(
    private val productRepository: ProductRepository
) {
    suspend operator fun invoke(lat: Double, lng: Double): Result<List<Product>> {
        return productRepository.getRecommendations(lat, lng)
    }
}
