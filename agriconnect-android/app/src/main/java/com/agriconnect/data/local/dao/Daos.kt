package com.agriconnect.data.local.dao

import androidx.room.*
import com.agriconnect.data.local.entities.CartEntity
import com.agriconnect.data.local.entities.NotificationEntity
import com.agriconnect.data.local.entities.ProductEntity
import kotlinx.coroutines.flow.Flow

// ─── Product DAO ──────────────────────────────────────────────────────────
@Dao
interface ProductDao {
    @Query("SELECT * FROM products ORDER BY cachedAt DESC")
    fun getAllProducts(): Flow<List<ProductEntity>>

    @Query("SELECT * FROM products WHERE id = :id")
    suspend fun getProductById(id: String): ProductEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertProducts(products: List<ProductEntity>)

    @Query("DELETE FROM products WHERE cachedAt < :expiryTime")
    suspend fun deleteExpiredProducts(expiryTime: Long)

    @Query("DELETE FROM products")
    suspend fun clearAll()
}

// ─── Cart DAO ─────────────────────────────────────────────────────────────
@Dao
interface CartDao {
    @Query("SELECT * FROM cart_items WHERE savedForLater = 0")
    fun getCartItems(): Flow<List<CartEntity>>

    @Query("SELECT * FROM cart_items WHERE savedForLater = 1")
    fun getSavedItems(): Flow<List<CartEntity>>

    @Query("SELECT COUNT(*) FROM cart_items WHERE savedForLater = 0")
    fun getCartCount(): Flow<Int>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertItem(item: CartEntity)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertItems(items: List<CartEntity>)

    @Query("DELETE FROM cart_items WHERE id = :itemId")
    suspend fun deleteItem(itemId: String)

    @Query("DELETE FROM cart_items")
    suspend fun clearCart()

    @Query("UPDATE cart_items SET quantity = :qty WHERE id = :itemId")
    suspend fun updateQuantity(itemId: String, qty: Float)

    @Query("UPDATE cart_items SET savedForLater = :saved WHERE id = :itemId")
    suspend fun updateSavedForLater(itemId: String, saved: Boolean)
}

// ─── Notification DAO ─────────────────────────────────────────────────────
@Dao
interface NotificationDao {
    @Query("SELECT * FROM notifications ORDER BY createdAt DESC")
    fun getAllNotifications(): Flow<List<NotificationEntity>>

    @Query("SELECT COUNT(*) FROM notifications WHERE isRead = 0")
    fun getUnreadCount(): Flow<Int>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertNotifications(notifications: List<NotificationEntity>)

    @Query("UPDATE notifications SET isRead = 1 WHERE id = :id")
    suspend fun markRead(id: String)

    @Query("UPDATE notifications SET isRead = 1")
    suspend fun markAllRead()

    @Query("DELETE FROM notifications WHERE id = :id")
    suspend fun deleteNotification(id: String)
}
