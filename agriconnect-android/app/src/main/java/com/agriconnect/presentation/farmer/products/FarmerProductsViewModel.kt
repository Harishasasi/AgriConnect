package com.agriconnect.presentation.farmer.products

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.MessageResponse
import com.agriconnect.data.remote.dto.ProductListResponse
import com.agriconnect.presentation.farmer.dashboard.UiState
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import javax.inject.Inject

@HiltViewModel
class FarmerProductsViewModel @Inject constructor(
    private val apiService: ApiService
) : ViewModel() {

    private val _productsState = MutableStateFlow<UiState<ProductListResponse>>(UiState.Idle)
    val productsState: StateFlow<UiState<ProductListResponse>> = _productsState.asStateFlow()

    private val _deleteState = MutableStateFlow<UiState<MessageResponse>>(UiState.Idle)
    val deleteState: StateFlow<UiState<MessageResponse>> = _deleteState.asStateFlow()

    fun fetchProducts(status: String = "all") {
        viewModelScope.launch {
            _productsState.value = UiState.Loading
            try {
                val response = apiService.getFarmerProducts(status = status)
                if (response.isSuccessful && response.body() != null) {
                    _productsState.value = UiState.Success(response.body()!!)
                } else {
                    _productsState.value = UiState.Error("Failed to fetch products")
                }
            } catch (e: Exception) {
                _productsState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }

    fun deleteProduct(productId: String) {
        viewModelScope.launch {
            _deleteState.value = UiState.Loading
            try {
                val response = apiService.deleteProduct(productId)
                if (response.isSuccessful) {
                    _deleteState.value = UiState.Success(response.body() ?: MessageResponse("Deleted"))
                } else {
                    _deleteState.value = UiState.Error("Delete failed")
                }
            } catch (e: Exception) {
                _deleteState.value = UiState.Error(e.message ?: "Error")
            }
        }
    }

    fun toggleActive(productId: String, isActive: Boolean) {
        viewModelScope.launch {
            try {
                val isActiveBody = isActive.toString().toRequestBody("text/plain".toMediaTypeOrNull())
                apiService.updateProduct(
                    productId = productId,
                    image = null,
                    name = null,
                    pricePerUnit = null,
                    stockAvailable = null,
                    isActive = isActiveBody
                )
                fetchProducts()
            } catch (e: Exception) {
                // silent fail for toggle
            }
        }
    }

    fun resetDeleteState() {
        _deleteState.value = UiState.Idle
    }
}
