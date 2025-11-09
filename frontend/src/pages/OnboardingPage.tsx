/**
 * 入职引导页面
 * 引导用户开始创建档案
 */

import { useNavigate } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'

export default function OnboardingPage() {
  const navigate = useNavigate()

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100 flex items-center justify-center p-4">
      <div className="max-w-2xl w-full">
        {/* Welcome Card */}
        <div className="bg-white rounded-2xl shadow-xl p-12 space-y-8">
          {/* Header */}
          <div className="text-center space-y-4">
            <h1 className="text-4xl font-bold text-primary-900">
              欢迎来到「未来自我」
            </h1>
            <p className="text-lg text-gray-600">
              通过与未来的自己对话，探索职业可能性
            </p>
          </div>

          {/* Steps */}
          <div className="space-y-4">
            <div className="flex items-start gap-4">
              <div className="flex-shrink-0 w-8 h-8 bg-primary-600 text-white rounded-full flex items-center justify-center font-semibold">
                1
              </div>
              <div>
                <h3 className="font-semibold text-gray-900 mb-1">
                  完成当前档案
                </h3>
                <p className="text-gray-600">
                  告诉我们你现在的状态、价值观和生命故事
                </p>
              </div>
            </div>

            <div className="flex items-start gap-4">
              <div className="flex-shrink-0 w-8 h-8 bg-primary-600 text-white rounded-full flex items-center justify-center font-semibold">
                2
              </div>
              <div>
                <h3 className="font-semibold text-gray-900 mb-1">
                  创建未来人设
                </h3>
                <p className="text-gray-600">
                  想象 3 年后的你，创建 1-3 个未来可能性
                </p>
              </div>
            </div>

            <div className="flex items-start gap-4">
              <div className="flex-shrink-0 w-8 h-8 bg-primary-600 text-white rounded-full flex items-center justify-center font-semibold">
                3
              </div>
              <div>
                <h3 className="font-semibold text-gray-900 mb-1">
                  写信与对话
                </h3>
                <p className="text-gray-600">
                  给未来的自己写信，获得回信，进行深度对话
                </p>
              </div>
            </div>

            <div className="flex items-start gap-4">
              <div className="flex-shrink-0 w-8 h-8 bg-primary-600 text-white rounded-full flex items-center justify-center font-semibold">
                4
              </div>
              <div>
                <h3 className="font-semibold text-gray-900 mb-1">
                  获得洞见
                </h3>
                <p className="text-gray-600">
                  查看 AI 生成的职业洞见报告 (WOOP 框架)
                </p>
              </div>
            </div>
          </div>

          {/* CTA */}
          <div className="pt-4">
            <button
              onClick={() => navigate('/profile/questionnaire')}
              className="w-full flex items-center justify-center gap-3 bg-primary-600 hover:bg-primary-700 text-white font-semibold py-4 px-6 rounded-lg transition-colors"
            >
              <span>开始旅程</span>
              <ArrowRight className="w-5 h-5" />
            </button>
          </div>

          {/* Info */}
          <div className="text-center text-sm text-gray-500">
            <p>预计完成时间：15-20 分钟</p>
            <p className="mt-1">您的数据采用匿名方式存储</p>
          </div>
        </div>
      </div>
    </div>
  )
}

