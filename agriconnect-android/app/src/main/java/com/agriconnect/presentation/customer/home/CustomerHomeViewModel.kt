package com.agriconnect.presentation.customer.home

import android.annotation.SuppressLint
import android.content.Context
import android.location.Geocoder
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.CategoryDto
import com.agriconnect.data.remote.dto.ProductDto
import com.agriconnect.presentation.farmer.dashboard.UiState
import com.google.android.gms.location.LocationServices
import com.google.android.gms.location.Priority
import dagger.hilt.android.lifecycle.HiltViewModel
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.tasks.await
import java.util.Locale
import javax.inject.Inject

@HiltViewModel
class CustomerHomeViewModel @Inject constructor(
    private val apiService: ApiService,
    @ApplicationContext private val context: Context
) : ViewModel() {

    private val _productsState = MutableStateFlow<UiState<List<ProductDto>>>(UiState.Idle)
    val productsState: StateFlow<UiState<List<ProductDto>>> = _productsState.asStateFlow()

    private val _categoriesState = MutableStateFlow<UiState<List<CategoryDto>>>(UiState.Idle)
    val categoriesState: StateFlow<UiState<List<CategoryDto>>> = _categoriesState.asStateFlow()

    private val _locationName = MutableStateFlow("Detecting location...")
    val locationName: StateFlow<String> = _locationName.asStateFlow()

    // Store current lat/lng for re-fetches
    private var currentLat = 18.5204  // Default: Pune
    private var currentLng = 73.8567

    init {
        fetchCategories()
        // Products will be fetched once location is available
        // But also fetch immediately with default Pune location so UI isn't empty
        fetchProducts(currentLat, currentLng)
    }

    @SuppressLint("MissingPermission")
    fun fetchLocationAndProducts() {
        viewModelScope.launch {
            try {
                val fusedClient = LocationServices.getFusedLocationProviderClient(context)
                val location = fusedClient.getCurrentLocation(
                    Priority.PRIORITY_HIGH_ACCURACY,
                    null
                ).await()

                if (location != null) {
                    currentLat = location.latitude
                    currentLng = location.longitude
                    // Reverse geocode
                    try {
                        val geocoder = Geocoder(context, Locale.getDefault())
                        @Suppress("DEPRECATION")
                        val addresses = geocoder.getFromLocation(currentLat, currentLng, 1)
                        if (!addresses.isNullOrEmpty()) {
                            val addr = addresses[0]
                            val locality = addr.locality ?: addr.subAdminArea ?: ""
                            val state = addr.adminArea ?: ""
                            _locationName.value = if (locality.isNotEmpty()) "$locality, $state" else state
                        }
                    } catch (_: Exception) {
                        _locationName.value = "Your Location"
                    }
                    fetchProducts(currentLat, currentLng)
                } else {
                    _locationName.value = "Pune, Maharashtra"
                    fetchProducts(currentLat, currentLng)
                }
            } catch (e: Exception) {
                _locationName.value = "Pune, Maharashtra"
                fetchProducts(currentLat, currentLng)
            }
        }
    }

    private fun fetchCategories() {
        viewModelScope.launch {
            _categoriesState.value = UiState.Loading
            try {
                val response = apiService.getCategories()
                if (response.isSuccessful && response.body() != null) {
                    _categoriesState.value = UiState.Success(response.body()!!)
                } else {
                    _categoriesState.value = UiState.Error("Failed to load categories")
                }
            } catch (e: Exception) {
                _categoriesState.value = UiState.Error(e.message ?: "Failed")
            }
        }
    }

    fun fetchProductsByCategory(categoryId: Int?) {
        fetchProducts(currentLat, currentLng, categoryId)
    }

    // Also keep fetchProducts(categoryId) for backward compatibility
    fun fetchProducts(categoryId: Int? = null) {
        fetchProducts(currentLat, currentLng, categoryId)
    }

    private fun fetchProducts(lat: Double, lng: Double, categoryId: Int? = null) {
        viewModelScope.launch {
            _productsState.value = UiState.Loading
            try {
                // Use a large radius to ensure products are shown
                // The backend will filter by delivery_radius_km of each product
                val radius = 200
                val response = apiService.getProducts(
                    lat = lat,
                    lng = lng,
                    radiusKm = radius,
                    categoryId = categoryId
                )
                if (response.isSuccessful && response.body() != null) {
                    _productsState.value = UiState.Success(response.body()!!.items)
                } else {
                    _productsState.value = UiState.Error("Failed to fetch products (${response.code()})")
                }
            } catch (e: Exception) {
                _productsState.value = UiState.Error(e.message ?: "Network error")
            }
        }
    }
}
