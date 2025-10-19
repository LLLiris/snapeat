<template>
  <div class="sunburst-chart">
    <div class="chart-header">
      <h3>营养构成分析</h3>
      <p>点击扇区查看详细构成</p>
    </div>
    <div ref="chartContainer" class="chart-container"></div>
    <div class="chart-legend">
      <div class="legend-item" v-for="item in legendData" :key="item.name">
        <div class="legend-color" :style="{ backgroundColor: item.color }"></div>
        <span class="legend-text">{{ item.name }}</span>
        <span class="legend-value">{{ item.value }}{{ item.unit }}</span>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'SunburstChart',
  props: {
    nutritionData: {
      type: Object,
      required: true,
      default: () => ({
        calories: 0,
        protein: 0,
        carbs: 0,
        fat: 0
      })
    },
    foodDetails: {
      type: Array,
      default: () => []
    }
  },
  data() {
    return {
      chart: null,
      legendData: []
    }
  },
  computed: {
    chartData() {
      const { calories, protein, carbs, fat } = this.nutritionData
      
      // 计算三大营养素的热量贡献
      const proteinCalories = protein * 4
      const carbsCalories = carbs * 4
      const fatCalories = fat * 9
      
      // 构建旭日图数据结构
      const data = [
        {
          name: '总热量',
          value: calories,
          itemStyle: {
            color: '#667eea'
          },
          children: [
            {
              name: '蛋白质',
              value: proteinCalories,
              itemStyle: {
                color: '#28a745'
              },
              children: this.getProteinSources()
            },
            {
              name: '碳水化合物',
              value: carbsCalories,
              itemStyle: {
                color: '#ffc107'
              },
              children: this.getCarbsSources()
            },
            {
              name: '脂肪',
              value: fatCalories,
              itemStyle: {
                color: '#fd7e14'
              },
              children: this.getFatSources()
            }
          ]
        }
      ]
      
      return data
    }
  },
  mounted() {
    this.initChart()
    this.updateLegend()
  },
  watch: {
    nutritionData: {
      handler() {
        this.updateChart()
        this.updateLegend()
      },
      deep: true
    }
  },
  beforeUnmount() {
    if (this.chart) {
      this.chart.dispose()
    }
  },
  methods: {
    initChart() {
      this.chart = echarts.init(this.$refs.chartContainer)
      this.updateChart()
      
      // 添加点击事件
      this.chart.on('click', (params) => {
        if (params.data.children && params.data.children.length > 0) {
          // 如果有子节点，展开显示
          this.expandSector(params.data)
        }
      })
      
      // 添加鼠标悬停效果
      this.chart.on('mouseover', (params) => {
        this.highlightSector(params.data)
      })
    },
    
    updateChart() {
      if (!this.chart) return
      
      const option = {
        tooltip: {
          trigger: 'item',
          formatter: (params) => {
            const { name, value } = params.data
            if (name === '总热量') {
              return `${name}: ${value} kcal`
            } else if (['蛋白质', '碳水化合物', '脂肪'].includes(name)) {
              const percentage = ((value / this.nutritionData.calories) * 100).toFixed(1)
              return `${name}: ${value} kcal (${percentage}%)`
            } else {
              // 食物来源
              const parentName = params.treePathInfo[params.treePathInfo.length - 2].name
              const percentage = ((value / this.getNutrientTotal(parentName)) * 100).toFixed(1)
              return `${name}<br/>${parentName}: ${value} kcal (${percentage}%)`
            }
          }
        },
        series: [
          {
            type: 'sunburst',
            data: this.chartData,
            radius: [30, '90%'],
            center: ['50%', '50%'],
            sort: null,
            emphasis: {
              focus: 'ancestor'
            },
            levels: [
              {},
              {
                r0: '15%',
                r: '35%',
                itemStyle: {
                  borderWidth: 2,
                  borderColor: '#fff'
                },
                label: {
                  rotate: 'tangential',
                  fontSize: 14,
                  fontWeight: 'bold'
                }
              },
              {
                r0: '35%',
                r: '70%',
                itemStyle: {
                  borderWidth: 1,
                  borderColor: '#fff'
                },
                label: {
                  position: 'outside',
                  padding: 3,
                  silent: false,
                  fontSize: 12
                }
              },
              {
                r0: '70%',
                r: '85%',
                itemStyle: {
                  borderWidth: 1,
                  borderColor: '#fff'
                },
                label: {
                  position: 'outside',
                  padding: 3,
                  silent: false,
                  fontSize: 10
                }
              }
            ],
            animationType: 'scale',
            animationEasing: 'elasticOut',
            animationDelay: (idx) => Math.random() * 200
          }
        ]
      }
      
      this.chart.setOption(option, true)
    },
    
    getProteinSources() {
      return this.foodDetails.map(food => ({
        name: food.food_name,
        value: (food.protein || 0) * 4,
        itemStyle: {
          color: this.generateColor('#28a745', 0.7)
        }
      })).filter(item => item.value > 0)
    },
    
    getCarbsSources() {
      return this.foodDetails.map(food => ({
        name: food.food_name,
        value: (food.carbohydrate || 0) * 4,
        itemStyle: {
          color: this.generateColor('#ffc107', 0.7)
        }
      })).filter(item => item.value > 0)
    },
    
    getFatSources() {
      return this.foodDetails.map(food => ({
        name: food.food_name,
        value: (food.fat || 0) * 9,
        itemStyle: {
          color: this.generateColor('#fd7e14', 0.7)
        }
      })).filter(item => item.value > 0)
    },
    
    generateColor(baseColor, opacity) {
      // 生成基于基础颜色的变体
      const colors = [
        baseColor,
        baseColor + '80',
        baseColor + '60',
        baseColor + '40'
      ]
      return colors[Math.floor(Math.random() * colors.length)]
    },
    
    getNutrientTotal(nutrientName) {
      switch (nutrientName) {
        case '蛋白质':
          return this.nutritionData.protein * 4
        case '碳水化合物':
          return this.nutritionData.carbs * 4
        case '脂肪':
          return this.nutritionData.fat * 9
        default:
          return 0
      }
    },
    
    expandSector(data) {
      // 实现扇区展开动画
      this.chart.dispatchAction({
        type: 'sunburstRootToNode',
        targetNode: data
      })
    },
    
    highlightSector(data) {
      // 实现扇区高亮效果
      this.chart.dispatchAction({
        type: 'highlight',
        dataIndex: data.dataIndex
      })
    },
    
    updateLegend() {
      const { calories, protein, carbs, fat } = this.nutritionData
      this.legendData = [
        {
          name: '总热量',
          value: calories,
          unit: ' kcal',
          color: '#667eea'
        },
        {
          name: '蛋白质',
          value: protein,
          unit: ' g',
          color: '#28a745'
        },
        {
          name: '碳水化合物',
          value: carbs,
          unit: ' g',
          color: '#ffc107'
        },
        {
          name: '脂肪',
          value: fat,
          unit: ' g',
          color: '#fd7e14'
        }
      ]
    }
  }
}
</script>

<style scoped>
.sunburst-chart {
  background: white;
  border-radius: 15px;
  padding: 20px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
  margin-bottom: 20px;
}

.chart-header {
  text-align: center;
  margin-bottom: 20px;
}

.chart-header h3 {
  margin: 0 0 5px 0;
  color: #333;
  font-size: 1.2rem;
  font-weight: 600;
}

.chart-header p {
  margin: 0;
  color: #666;
  font-size: 0.9rem;
}

.chart-container {
  width: 100%;
  height: 400px;
  margin-bottom: 20px;
}

.chart-legend {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 10px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
}

.legend-text {
  font-size: 0.9rem;
  color: #333;
  font-weight: 500;
  flex: 1;
}

.legend-value {
  font-size: 0.9rem;
  color: #666;
  font-weight: 600;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .chart-container {
    height: 300px;
  }
  
  .chart-legend {
    grid-template-columns: 1fr;
  }
}

/* 动画效果 */
.sunburst-chart {
  transition: all 0.3s ease;
}

.sunburst-chart:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.12);
}
</style>