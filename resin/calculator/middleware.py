"""
表单提交安全防护中间件
实现频率限制、IP黑名单等安全措施
"""
import time
import logging
from django.core.cache import cache
from django.http import JsonResponse, HttpResponse
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)

class RateLimitMiddleware(MiddlewareMixin):
    """
    表单提交频率限制中间件
    防止恶意用户短时间内大量提交表单
    """
    
    def __init__(self, get_response=None):
        super().__init__(get_response)
        # 不同类型请求的限制配置
        self.rate_limits = {
            'calculator': {'requests': 10, 'window': 60},  # 计算器：1分钟10次
            'feedback': {'requests': 3, 'window': 300},    # 反馈：5分钟3次
            'auth': {'requests': 5, 'window': 300},        # 认证：5分钟5次
            'default': {'requests': 20, 'window': 60},     # 默认：1分钟20次
        }
    
    def process_request(self, request):
        # 只对POST请求进行限制
        if request.method != 'POST':
            return None
            
        # 获取客户端IP
        ip = self.get_client_ip(request)
        
        # 根据URL路径确定限制类型
        limit_type = self.get_limit_type(request.path)
        
        # 检查频率限制
        if self.is_rate_limited(ip, limit_type):
            logger.warning(f"Rate limit exceeded for IP {ip} on {request.path}")
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                response = JsonResponse({
                    'success': False, 
                    'error': '提交过于频繁，请稍后再试'
                }, status=429)
                response.status_code = 429
                return response
            else:
                response = HttpResponse("请求过于频繁，请稍后再试", status=429)
                response.status_code = 429
                return response
        
        return None
    
    def get_client_ip(self, request):
        """获取客户端真实IP地址"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def get_limit_type(self, path):
        """根据URL路径确定限制类型"""
        if '/calculator/' in path and ('home' in path or 'calculate' in path):
            return 'calculator'
        elif '/feedback/' in path:
            return 'feedback'
        elif any(auth_path in path for auth_path in ['/login/', '/signup/', '/password/']):
            return 'auth'
        else:
            return 'default'
    
    def is_rate_limited(self, ip, limit_type):
        """检查是否超过频率限制"""
        config = self.rate_limits.get(limit_type, self.rate_limits['default'])
        cache_key = f"rate_limit:{limit_type}:{ip}"
        
        # 获取当前时间窗口内的请求次数
        current_requests = cache.get(cache_key, 0)
        
        if current_requests >= config['requests']:
            return True
        
        # 增加请求计数
        cache.set(cache_key, current_requests + 1, config['window'])
        return False


class SecurityMiddleware(MiddlewareMixin):
    """
    安全防护中间件
    检测可疑行为和恶意请求
    """
    
    def process_request(self, request):
        # 检查请求大小
        if hasattr(request, 'body') and len(request.body) > 1024 * 1024:  # 1MB限制
            logger.warning(f"Large request body from IP {self.get_client_ip(request)}")
            return JsonResponse({'error': '请求数据过大'}, status=413)
        
        # 检查可疑的User-Agent
        user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
        suspicious_agents = ['bot', 'crawler', 'spider', 'scraper']
        
        if any(agent in user_agent for agent in suspicious_agents) and request.method == 'POST':
            logger.warning(f"Suspicious user agent: {user_agent} from IP {self.get_client_ip(request)}")
            return JsonResponse({'error': '请求被拒绝'}, status=403)
        
        return None
    
    def get_client_ip(self, request):
        """获取客户端真实IP地址"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
