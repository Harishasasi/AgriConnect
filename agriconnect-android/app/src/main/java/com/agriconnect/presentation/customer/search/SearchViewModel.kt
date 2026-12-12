package com.agriconnect.presentation.customer.search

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
class SearchViewModel @Inject constructor(
    private val apiService: ApiService
) : ViewModel() {

    private val _searchState = MutableStateFlow<UiState<List<ProductDto>>>(UiState.Idle)
    val searchState: StateFlow<UiState<List<ProductDto>>> = _searchState.asStateFlow()

    private val _autocompleteState = MutableStateFlow<List<String>>(emptyList())
    val autocompleteState: StateFlow<List<String>> = _autocompleteState.asStateFlow()

    fun search(query: String) {
        if (query.isBlank()) return
        viewModelScope.launch {
            _searchState.value = UiState.Loading
            try {
                // Search with no location filter (radius=999) so all matching products show
                val response = apiService.getProducts(
                    lat = 18.5204,  // centre of India roughly
                    lng = 73.8567,
                    radiusKm = 999,
                    search = query
                )
                if (response.isSuccessful && response.body() != null) {
                    _searchState.value = UiState.Success(response.body()!!.items)
                } else {
                    _searchState.value = UiState.Error("Search failed (${response.code()})")
                }
            } catch (e: Exception) {
                _searchState.value = UiState.Error(e.message ?: "Network error")
            }
        }
    }

    fun clearSearch() {
        _searchState.value = UiState.Idle
        _autocompleteState.value = emptyList()
    }
}
