/**
 * F5.2 + F5.3: 查看报告页面
 * TODO: 实现 WOOP 报告展示和轮询
 */

export default function ReportPage() {
  return (
    <div className="min-h-screen bg-gray-50 p-4">
      <div className="max-w-4xl mx-auto py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">
          你的职业洞见报告
        </h1>
        <div className="bg-white rounded-lg shadow p-8">
          <p className="text-gray-600">
            TODO: 展示 WOOP 框架报告
          </p>
          <ul className="mt-4 space-y-2 text-sm text-gray-500">
            <li>W - Wish (愿望)</li>
            <li>O - Outcome (结果)</li>
            <li>O - Obstacle (障碍)</li>
            <li>P - Plan (计划)</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

