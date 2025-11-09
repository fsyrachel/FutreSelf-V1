/**
 * F6.1: 首页导航
 * 简化的首页，仅展示两个核心入口
 */

import { useNavigate } from 'react-router-dom'
import { useUserStore } from '@/stores/userStore'
import { Mail, Inbox } from 'lucide-react'

export default function HomePage() {
  const navigate = useNavigate()
  const { reset } = useUserStore()
  const isDevelopment = import.meta.env.VITE_APP_ENV === 'development'

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100 flex items-center justify-center p-4">
      <div className="max-w-md w-full space-y-8">
        {/* Header */}
        <div className="text-center">
          <h1 className="text-4xl font-bold text-primary-900 mb-2">
            未来自我
          </h1>
          <p className="text-primary-700">
            探索你的职业可能性
          </p>
        </div>

        {/* Main Actions */}
        <div className="bg-white rounded-2xl shadow-xl p-8 space-y-4">
          {/* 写信 */}
          <button
            onClick={() => navigate('/letter/write')}
            className="w-full flex items-center justify-center gap-3 bg-primary-600 hover:bg-primary-700 text-white font-semibold py-4 px-6 rounded-lg transition-colors"
          >
            <Mail className="w-5 h-5" />
            <span>写信给未来</span>
          </button>

          {/* 收信箱 */}
          <button
            onClick={() => navigate('/inbox')}
            className="w-full flex items-center justify-center gap-3 bg-white hover:bg-primary-50 text-primary-600 font-semibold py-4 px-6 rounded-lg border-2 border-primary-600 transition-colors"
          >
            <Inbox className="w-5 h-5" />
            <span>查看收信箱</span>
          </button>
        </div>

        {/* F6.7: 开发环境重置按钮 */}
        {isDevelopment && (
          <div className="text-center">
            <button
              onClick={reset}
              className="text-sm text-red-600 hover:text-red-700 underline"
            >
              重置会话 (开发专用)
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

