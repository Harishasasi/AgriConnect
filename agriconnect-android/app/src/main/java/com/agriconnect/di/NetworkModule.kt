package com.agriconnect.di

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import com.agriconnect.data.remote.ApiClient
import com.agriconnect.data.remote.ApiService
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import kotlinx.coroutines.flow.firstOrNull
import kotlinx.coroutines.runBlocking
import okhttp3.Interceptor
import okhttp3.Response
import javax.inject.Singleton

// DataStore extension for token storage
val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "agri_prefs")

object DataStoreKeys {
    val ACCESS_TOKEN = stringPreferencesKey("access_token")
    val USER_ROLE    = stringPreferencesKey("user_role")
    val USER_ID      = stringPreferencesKey("user_id")
    val USER_NAME    = stringPreferencesKey("user_name")
}

/**
 * Auth interceptor: reads token from DataStore and injects Bearer header.
 */
class AuthInterceptor(
    private val dataStore: DataStore<Preferences>
) : Interceptor {
    override fun intercept(chain: Interceptor.Chain): Response {
        val token = runBlocking {
            dataStore.data.firstOrNull()?.get(DataStoreKeys.ACCESS_TOKEN)
        }
        val request = if (token != null) {
            chain.request().newBuilder()
                .addHeader("Authorization", "Bearer $token")
                .build()
        } else {
            chain.request()
        }
        return chain.proceed(request)
    }
}

@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {

    @Provides
    @Singleton
    fun provideDataStore(@ApplicationContext context: Context): DataStore<Preferences> =
        context.dataStore

    @Provides
    @Singleton
    fun provideAuthInterceptor(dataStore: DataStore<Preferences>): AuthInterceptor =
        AuthInterceptor(dataStore)

    @Provides
    @Singleton
    fun provideApiService(authInterceptor: AuthInterceptor): ApiService =
        ApiClient.create(authInterceptor)
}
