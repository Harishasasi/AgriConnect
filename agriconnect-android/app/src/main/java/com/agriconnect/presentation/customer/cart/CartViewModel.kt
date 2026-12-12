package com.agriconnect.presentation.customer.cart

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.CartAddRequest
import com.agriconnect.data.remote.dto.CartResponseDto
import com.agriconnect.data.remote.dto.CartUpdateRequest
import com.agriconnect.presentation.farmer.dashboard.UiState
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class CartViewModel @Inject constructor(
    private val apiService: ApiService
) : ViewModel() {

    private val _cartState = MutableStateFlow<UiState<CartResponseDto>>(UiState.Idle)
    val cartState: StateFlow<UiState<CartResponseDto>> = _cartState.asStateFlow()

    init {
        fetchCart()
    }

    fun fetchCart() {
        viewModelScope.launch {
            _cartState.value = UiState.Loading
            try {
                val response = apiService.getCart()
                if (response.isSuccessful && response.body() != null) {
                    _cartState.value = UiState.Success(response.body()!!)
                } else {
                    _cartState.value = UiState.Error("Failed to load cart")
                }
            } catch (e: Exception) {
                _cartState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }

    fun updateQty(itemId: String, newQty: Float) {
        if (newQty <= 0) {
            removeItem(itemId)
            return
        }
        viewModelScope.launch {
            try {
                apiService.updateCartItem(itemId, CartUpdateRequest(newQty))
                fetchCart()
            } catch (e: Exception) {
                // handle error
            }
        }
    }

    fun removeItem(itemId: String) {
        viewModelScope.launch {
            try {
                apiService.removeCartItem(itemId)
                fetchCart()
            } catch (e: Exception) {
                // handle error
            }
        }
    }

    fun toggleSaveLater(itemId: String) {
        viewModelScope.launch {
            try {
                apiService.saveForLater(itemId)
                fetchCart()
            } catch (e: Exception) {
                // handle error
            }
        }
    }
}
