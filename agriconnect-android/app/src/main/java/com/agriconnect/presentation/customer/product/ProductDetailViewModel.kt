package com.agriconnect.presentation.customer.product

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.ProductDto
import com.agriconnect.presentation.farmer.dashboard.UiState
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class ProductDetailViewModel @Inject constructor(
    private val apiService: ApiService,
    savedStateHandle: SavedStateHandle
) : ViewModel() {

    private val productId: String = checkNotNull(savedStateHandle["productId"])
    
    private val _productState = MutableStateFlow<UiState<ProductDto>>(UiState.Idle)
    val productState: StateFlow<UiState<ProductDto>> = _productState.asStateFlow()

    private val _quantity = MutableStateFlow(1f)
    val quantity: StateFlow<Float> = _quantity.asStateFlow()

    init {
        fetchProductDetail()
    }

    private fun fetchProductDetail() {
        viewModelScope.launch {
            _productState.value = UiState.Loading
            try {
                val response = apiService.getProduct(productId)
                if (response.isSuccessful && response.body() != null) {
                    _productState.value = UiState.Success(response.body()!!)
                } else {
                    _productState.value = UiState.Error("Failed to fetch product details")
                }
            } catch (e: Exception) {
                _productState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }

    fun incrementQuantity(maxStock: Float) {
        if (_quantity.value < maxStock) {
            _quantity.value += 1f
        }
    }

    fun decrementQuantity() {
        if (_quantity.value > 1f) {
            _quantity.value -= 1f
        }
    }

    fun addToCart(onSuccess: () -> Unit, onError: (String) -> Unit = {}) {
        viewModelScope.launch {
            try {
                val req = com.agriconnect.data.remote.dto.CartAddRequest(productId, _quantity.value)
                val resp = apiService.addToCart(req)
                if (resp.isSuccessful) {
                    onSuccess()
                } else {
                    onError("Failed to add to cart")
                }
            } catch (e: Exception) {
                onError(e.message ?: "An error occurred")
            }
        }
    }
}
