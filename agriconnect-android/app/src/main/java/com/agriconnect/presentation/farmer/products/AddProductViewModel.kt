package com.agriconnect.presentation.farmer.products

import android.content.Context
import android.net.Uri
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.ProductDto
import com.agriconnect.presentation.farmer.dashboard.UiState
import dagger.hilt.android.lifecycle.HiltViewModel
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.toRequestBody
import javax.inject.Inject

@HiltViewModel
class AddProductViewModel @Inject constructor(
    private val apiService: ApiService,
    @ApplicationContext private val context: Context
) : ViewModel() {

    private val _uploadState = MutableStateFlow<UiState<ProductDto>>(UiState.Idle)
    val uploadState: StateFlow<UiState<ProductDto>> = _uploadState.asStateFlow()

    fun uploadProduct(
        name: String,
        price: String,
        stock: String,
        imageUri: Uri?
    ) {
        viewModelScope.launch {
            _uploadState.value = UiState.Loading
            try {
                // Defaulting some values for now
                val categoryId = "1".toRequestBody("text/plain".toMediaTypeOrNull())
                val isOrganic = "true".toRequestBody("text/plain".toMediaTypeOrNull())
                val quantity = "1".toRequestBody("text/plain".toMediaTypeOrNull())
                val unit = "kg".toRequestBody("text/plain".toMediaTypeOrNull())
                val priceBody = price.toRequestBody("text/plain".toMediaTypeOrNull())
                val stockBody = stock.toRequestBody("text/plain".toMediaTypeOrNull())
                val deliveryRadius = "50".toRequestBody("text/plain".toMediaTypeOrNull())
                val nameBody = name.toRequestBody("text/plain".toMediaTypeOrNull())

                var imagePart: MultipartBody.Part? = null
                
                if (imageUri != null) {
                    val inputStream = context.contentResolver.openInputStream(imageUri)
                    val bytes = inputStream?.readBytes()
                    inputStream?.close()
                    if (bytes != null) {
                        val requestBody = bytes.toRequestBody("image/jpeg".toMediaTypeOrNull())
                        imagePart = MultipartBody.Part.createFormData("image", "product.jpg", requestBody)
                    }
                }

                val response = apiService.createProduct(
                    image = imagePart,
                    name = nameBody,
                    categoryId = categoryId,
                    isOrganic = isOrganic,
                    quantity = quantity,
                    unit = unit,
                    pricePerUnit = priceBody,
                    stockAvailable = stockBody,
                    deliveryRadiusKm = deliveryRadius,
                    description = null,
                    harvestDate = null,
                    expiryDate = null,
                    latitude = null,
                    longitude = null
                )

                if (response.isSuccessful && response.body() != null) {
                    _uploadState.value = UiState.Success(response.body()!!)
                } else {
                    _uploadState.value = UiState.Error(response.errorBody()?.string() ?: "Upload failed")
                }
            } catch (e: Exception) {
                _uploadState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }
}
