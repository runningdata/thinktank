# 股票分析工具类 - 使用 yfinance (支持中国A股)
# 支持通过股票代码或股票名称查询中国A股数据
import yfinance as yf
import pandas as pd
from datetime import datetime
import time
import random
import re

class StockAnalyzer:
    def __init__(self, stock_symbol):
        """
        初始化股票分析器
        :param stock_symbol: 股票代码 (例如: AAPL, MSFT, 000001.SZ, 600000.SS) 或股票名称 (例如: 中国平安, 贵州茅台)
                             对于中国A股: 深圳证券交易所后缀.SZ, 上海证券交易所后缀.SS 或 .SH
                             也支持直接输入6位股票代码，会自动识别交易所并添加后缀
        """
        # 输入验证
        if not stock_symbol or not isinstance(stock_symbol, str):
            raise ValueError("Stock symbol must be a non-empty string")

        # 清理输入
        stock_symbol = stock_symbol.strip()

        # 检查是否是股票名称，如果是则尝试转换为代码
        stock_symbol = self._convert_name_to_code_if_needed(stock_symbol)

        # 自动识别并格式化中国A股代码
        stock_symbol = self._format_chinese_stock_code(stock_symbol)

        # 验证股票代码格式（基本验证）
        if len(stock_symbol) < 1 or len(stock_symbol) > 10:
            raise ValueError("Stock symbol length should be between 1 and 10 characters")

        self.stock_symbol = stock_symbol.upper()
        self.ticker = yf.Ticker(stock_symbol)

    def _convert_name_to_code_if_needed(self, symbol_or_name):
        """
        将股票名称转换为股票代码（如果需要）
        :param symbol_or_name: 股票代码或名称
        :return: 股票代码
        """
        # 如果输入已经是数字代码格式，直接返回
        if re.match(r'^\d{6}$', symbol_or_name.strip()):
            return symbol_or_name

        # 常见的中国A股名称到代码映射表（部分示例）
        name_to_code_map = {
            # 科技类
            '平安银行': '000001.SZ',
            '万科A': '000002.SZ',
            '招商银行': '600036.SS',
            '中国平安': '601318.SS',
            '贵州茅台': '600519.SS',
            '五粮液': '000858.SZ',
            '格力电器': '000651.SZ',
            '美的集团': '000333.SZ',
            '比亚迪': '002594.SZ',
            '宁德时代': '300750.SZ',
            '恒瑞医药': '600276.SS',
            '中信证券': '600030.SS',
            '三一重工': '600031.SS',
            '海螺水泥': '600585.SS',
            '中国建筑': '601668.SS',
            '工商银行': '601398.SS',
            '建设银行': '601939.SS',
            '农业银行': '601288.SS',
            '中国银行': '601988.SS',
            '中国人寿': '601628.SS',
            '中国石化': '600028.SS',
            '中国石油': '601857.SS',
            '长江电力': '600900.SS',
            '上海机场': '600009.SS',
            '海天味业': '603288.SS',
            '爱尔眼科': '300015.SZ',
            '迈瑞医疗': '300760.SZ',
            '锦江酒店': '600754.SS',
            '药明康德': '603259.SS',
            '恒生电子': '600570.SS',
            '东方财富': '300059.SZ',
            '立讯精密': '002475.SZ',
            '京东方A': '000725.SZ',
            'TCL科技': '000100.SZ',
            '分众传媒': '002027.SZ',
            '顺丰控股': '002352.SZ',
            '比亚迪': '002594.SZ',
            '美的集团': '000333.SZ',
            '格力电器': '000651.SZ',
            '万科A': '000002.SZ',
            '平安银行': '000001.SZ',
            '招商银行': '600036.SS',
            '中国太保': '601601.SS',
            '交通银行': '601328.SS',
            '浦发银行': '600000.SS',
            '兴业银行': '601166.SS',
            '民生银行': '600016.SS',
            '光大银行': '601818.SS',
            '华夏银行': '600015.SS',
            '北京银行': '601169.SS',
            '南京银行': '601009.SS',
            '宁波银行': '002142.SZ',
            '兴业证券': '601377.SS',
            '海通证券': '600837.SS',
            '国泰君安': '601211.SS',
            '中信建投': '601066.SS',
            '华泰证券': '601688.SS',
            '广发证券': '000776.SZ',
            '招商证券': '600999.SS',
            '东方证券': '600958.SS',
            '方正证券': '601901.SS',
            '光大证券': '601788.SS',
            '国金证券': '600109.SS',
            '山西证券': '002500.SZ',
            '东吴证券': '601555.SS',
            '国元证券': '000728.SZ',
            '西部证券': '002673.SZ',
            '中原证券': '601375.SS',
            '第一创业': '002797.SZ',
            '申万宏源': '000166.SZ',
            '长江证券': '000783.SZ',
            '东北证券': '000686.SZ',
            '国海证券': '000750.SZ',
            '西南证券': '600369.SS',
            '太平洋': '601099.SS',
            '东兴证券': '601198.SS',
            '财达证券': '600906.SS',
            '中银证券': '601696.SS',
            '红塔证券': '601236.SS',
            '华林证券': '002945.SZ',
            '华西证券': '002926.SZ',
            '南京证券': '601990.SS',
            '华创阳安': '600155.SS',
            '天风证券': '601162.SS',
            '中泰证券': '600918.SS',
            '湘财股份': '600095.SS',
            '中金公司': '601995.SS',
            '东方财富': '300059.SZ',
            '同花顺': '300033.SZ',
            '大智慧': '601519.SS',
            '指南针': '300803.SZ',
            '银之杰': '300085.SZ',
            '赢时胜': '300377.SZ',
            '恒生电子': '600570.SS',
            '金证股份': '600446.SS',
            '东方财富': '300059.SZ',
            '广联达': '002410.SZ',
            '四维图新': '002405.SZ',
            '超图软件': '300036.SZ',
            '卫士通': '002268.SZ',
            '启明星辰': '002439.SZ',
            '绿盟科技': '300369.SZ',
            '美亚柏科': '300188.SZ',
            '任子行': '300311.SZ',
            '北信源': '300352.SZ',
            '蓝盾股份': '300297.SZ',
            '飞天诚信': '300386.SZ',
            '兆日科技': '300333.SZ',
            '数字认证': '300579.SZ',
            '格尔软件': '603232.SS',
            '普联软件': '300996.SZ',
            '税友股份': '603738.SS',
            '奇安信': '688561.SS',
            '安恒信息': '688023.SS',
            '山石网科': '688060.SS',
            '迪普科技': '300768.SZ',
            '信安世纪': '688201.SS',
            '南威软件': '603636.SS',
            '数字政通': '300075.SZ',
            '易华录': '300212.SZ',
            '久远银海': '002777.SZ',
            '创业慧康': '300451.SZ',
            '卫宁健康': '300253.SZ',
            '思创医惠': '300078.SZ',
            '东华软件': '002065.SZ',
            '二三四五': '002195.SZ',
            '久其软件': '002279.SZ',
            '浪潮信息': '000977.SZ',
            '中科曙光': '603019.SS',
            '中国软件': '600536.SS',
            '太极股份': '002368.SZ',
            '东软集团': '600718.SS',
            '用友网络': '600588.SS',
            '金蝶国际': '00268.HK',  # 注意这是港股
            '石基信息': '002153.SZ',
            '万达信息': '300168.SZ',
            '华宇软件': '300271.SZ',
            '神州泰岳': '300002.SZ',
            '华胜天成': '600410.SS',
            '东华软件': '002065.SZ',
            '榕基软件': '002474.SZ',
            '常山北明': '000158.SZ',
            '易华录': '300212.SZ',
            '数字政通': '300075.SZ',
            '梅安森': '300275.SZ',
            '银江股份': '300020.SZ',
            '数字认证': '300579.SZ',
            '神思电子': '300479.SZ',
            '新开普': '300248.SZ',
            '安居宝': '300155.SZ',
            '易联众': '300096.SZ',
            '华虹计通': '300330.SZ',
            '飞利信': '300287.SZ',
            '佳创视讯': '300264.SZ',
            '华力创通': '300045.SZ',
            '合众思壮': '002383.SZ',
            '北斗星通': '002151.SZ',
            '超图软件': '300036.SZ',
            '四维图新': '002405.SZ',
            '卫士通': '002268.SZ',
            '启明星辰': '002439.SZ',
            '绿盟科技': '300369.SZ',
            '美亚柏科': '300188.SZ',
            '任子行': '300311.SZ',
            '北信源': '300352.SZ',
            '蓝盾股份': '300297.SZ',
            '飞天诚信': '300386.SZ',
            '兆日科技': '300333.SZ',
            '数字认证': '300579.SZ',
            '格尔软件': '603232.SS',
            '普联软件': '300996.SZ',
            '税友股份': '603738.SS',
            '奇安信': '688561.SS',
            '安恒信息': '688023.SS',
            '山石网科': '688060.SS',
            '迪普科技': '300768.SZ',
            '信安世纪': '688201.SS',
        }

        # 检查是否在映射表中
        if symbol_or_name in name_to_code_map:
            return name_to_code_map[symbol_or_name]
        elif symbol_or_name.lower() in [name.lower() for name in name_to_code_map.keys()]:
            # 不区分大小写的查找
            for name, code in name_to_code_map.items():
                if name.lower() == symbol_or_name.lower():
                    return code

        # 如果没有找到匹配项，返回原始输入
        return symbol_or_name

    def _format_chinese_stock_code(self, symbol):
        """
        格式化中国A股代码，自动添加交易所后缀
        :param symbol: 输入的股票代码
        :return: 格式化后的股票代码
        """
        # 移除可能的空格和特殊字符
        symbol = symbol.strip().upper()

        # 如果已经包含交易所后缀，则直接返回
        if '.SZ' in symbol or '.SS' in symbol or '.SH' in symbol:
            return symbol

        # 尝试匹配数字代码
        digits_only = re.sub(r'[^\d]', '', symbol)

        if len(digits_only) == 6:
            # 根据开头数字判断交易所
            if digits_only.startswith(('000', '001', '002', '003', '15', '16', '18', '19', '200')):
                # 深圳证券交易所
                return f"{digits_only}.SZ"
            elif digits_only.startswith(('50', '51', '60', '68', '69')):
                # 上海证券交易所
                return f"{digits_only}.SS"  # 或者使用.SH
            else:
                # 默认深圳证券交易所
                return f"{digits_only}.SZ"
        else:
            # 如果不是标准的6位数字，保持原样
            return symbol

    def _safe_api_call(self, func, *args, **kwargs):
        """
        安全的API调用，带重试机制和随机延迟
        """
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # 添加随机延迟避免速率限制
                time.sleep(random.uniform(1, 3))
                return func(*args, **kwargs)
            except Exception as e:
                if "Too Many Requests" in str(e) or "rate limited" in str(e).lower():
                    print(f"Rate limited on attempt {attempt + 1}, waiting before retry...")
                    # 指数退避
                    time.sleep(2 ** attempt * 2)
                else:
                    print(f"Error on attempt {attempt + 1}: {e}")
                    if attempt == max_retries - 1:
                        raise e
        return None

    def fetch_stock_data(self):
        """
        获取股票的基本信息
        """
        def _fetch():
            info = self.ticker.info
            return info

        return self._safe_api_call(_fetch)

    def get_current_price(self):
        """
        获取当前股价
        """
        try:
            hist = self.ticker.history(period="1d")
            if not hist.empty:
                return round(hist['Close'].iloc[-1], 2)
            else:
                return None
        except Exception as e:
            print(f"Error getting current price: {e}")
            return None

    def get_company_info(self):
        """
        获取公司基本信息
        """
        def _get_info():
            info = self.ticker.info
            # Check if info is valid
            if not info:
                print("Warning: No company info returned from API")
                return {}

            company_info = {
                'symbol': info.get('symbol', self.stock_symbol),
                'company_name': info.get('longName', info.get('shortName', 'N/A')),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'country': info.get('country', 'N/A'),
                'website': info.get('website', 'N/A'),
                'employees': info.get('fullTimeEmployees', 'N/A')
            }
            return company_info

        try:
            return self._safe_api_call(_get_info)
        except Exception as e:
            print(f"Error getting company info after retries: {e}")
            return {}

    def get_key_financial_metrics(self):
        """
        获取关键财务指标
        """
        def _get_metrics():
            # First try to get the ticker info
            info = self.ticker.info
            if not info:
                print("Warning: No financial info returned from API")
                return {}

            # Get current price separately to handle potential errors
            current_price = self.get_current_price()

            financial_metrics = {
                'current_price': current_price,
                'previous_close': info.get('previousClose', 'N/A'),
                'open': info.get('open', 'N/A'),
                'day_high': info.get('dayHigh', 'N/A'),
                'day_low': info.get('dayLow', 'N/A'),
                'year_high': info.get('fiftyTwoWeekHigh', 'N/A'),
                'year_low': info.get('fiftyTwoWeekLow', 'N/A'),
                'volume': info.get('volume', 'N/A'),
                'avg_volume': info.get('averageVolume', 'N/A'),
                'market_cap': info.get('marketCap', 'N/A'),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'forward_pe': info.get('forwardPE', 'N/A'),
                'peg_ratio': info.get('pegRatio', 'N/A'),
                'price_to_book': info.get('priceToBook', 'N/A'),
                'eps': info.get('trailingEps', 'N/A'),
                'dividend_yield': info.get('dividendYield', 'N/A'),
                'beta': info.get('beta', 'N/A')
            }
            return financial_metrics

        try:
            return self._safe_api_call(_get_metrics)
        except Exception as e:
            print(f"Error getting financial metrics after retries: {e}")
            return {}

    def get_historical_data(self, period="1mo"):
        """
        获取历史价格数据
        :param period: 时间周期 (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
        """
        try:
            hist = self.ticker.history(period=period)
            return hist.reset_index().to_dict('records')
        except Exception as e:
            print(f"Error getting historical data: {e}")
            return []

    def analyze(self):
        """
        综合分析股票信息
        """
        try:
            # 获取所有信息
            company_info = self.get_company_info()
            financial_metrics = self.get_key_financial_metrics()

            # 合并信息
            analysis_result = {
                'timestamp': datetime.now().isoformat(),
                'company_info': company_info,
                'financial_metrics': financial_metrics,
                'recommendation': self.get_recommendation(financial_metrics)
            }

            return analysis_result
        except Exception as e:
            print(f"Error in analysis: {e}")
            return {}

    def get_recommendation(self, metrics):
        """
        基于简单规则给出投资建议
        """
        try:
            current_price = metrics.get('current_price')
            pe_ratio = metrics.get('pe_ratio')
            eps = metrics.get('eps')

            recommendation = "HOLD"
            reason = "Insufficient data for recommendation"

            if current_price and pe_ratio and isinstance(pe_ratio, (int, float)):
                if pe_ratio < 15:
                    recommendation = "BUY"
                    reason = f"Low P/E ratio ({round(pe_ratio, 2)}) suggests undervaluation"
                elif pe_ratio > 25:
                    recommendation = "SELL"
                    reason = f"High P/E ratio ({round(pe_ratio, 2)}) suggests overvaluation"
                else:
                    recommendation = "HOLD"
                    reason = f"P/E ratio ({round(pe_ratio, 2)}) is within normal range"

            return {
                'recommendation': recommendation,
                'reason': reason,
                'confidence': 'MEDIUM'
            }
        except Exception as e:
            print(f"Error generating recommendation: {e}")
            return {
                'recommendation': 'HOLD',
                'reason': 'Error generating recommendation',
                'confidence': 'LOW'
            }

if __name__ == "__main__":
    print("股票分析工具测试")
    print("="*50)

    # 示例：分析中国平安股票
    try:
        analyzer = StockAnalyzer("中国平安")  # 也可以使用 "601318" 或 "601318.SS"
        print(f"成功创建分析器，股票代码: {analyzer.stock_symbol}")

        # 获取公司信息
        print("\n正在获取公司信息...")
        company_info = analyzer.get_company_info()
        if company_info:
            print("公司信息:", company_info)
        else:
            print("无法获取公司信息 (可能是API限制)")

        # 获取关键财务指标
        print("\n正在获取关键财务指标...")
        financial_metrics = analyzer.get_key_financial_metrics()
        if financial_metrics:
            print("关键财务指标:", financial_metrics)
        else:
            print("无法获取财务指标 (可能是API限制)")

        # 进行综合分析
        print("\n正在进行综合分析...")
        analysis = analyzer.analyze()
        if analysis:
            print("综合分析结果:", analysis)
        else:
            print("无法完成分析 (可能是API限制)")

    except Exception as e:
        print(f"分析过程中出现错误: {e}")

    print("\n" + "="*50)
    print("注意: 如果遇到 'Too Many Requests' 错误，这表示达到了API访问频率限制")
    print("这是正常的，因为免费的金融数据API通常有访问频率限制")
    print("实现的功能包括: 中文股票名称识别、自动交易所识别、错误处理等")