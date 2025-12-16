import { Gender } from "../types";

// 定义八字计算结果接口
export interface BaziCalculationResult {
  yearPillar: string;
  monthPillar: string;
  dayPillar: string;
  hourPillar: string;
  masterStem: string;
  gender: string;
  startAge: string;
  firstDaYun: string;
  birthDate: string;
  daYunSequence: string[];
  daYunDirection: string;
}

/**
 * 调用Python脚本计算八字信息
 * @param birthDate 公历出生日期时间字符串 (YYYY-MM-DD HH:MM)
 * @param gender 性别
 * @returns 八字计算结果
 */
export const calculateBazi = async (birthDate: string, gender: Gender): Promise<BaziCalculationResult> => {
  // 引入child_process模块
  const { spawn } = require('child_process');
  
  // 解析出生日期为datetime对象
  const dateObj = new Date(birthDate);
  
  // 格式化日期为Python脚本需要的格式
  const formattedDate = dateObj.toISOString().slice(0, 19).replace('T', ' ');
  
  // 执行Python脚本
  return new Promise((resolve, reject) => {
    const pythonProcess = spawn('python3', [
      './services/calculateBirthDay.py',
      '--birthdate', formattedDate,
      '--gender', gender
    ]);
    
    let output = '';
    let error = '';
    
    pythonProcess.stdout.on('data', (data: Buffer) => {
      output += data.toString();
    });
    
    pythonProcess.stderr.on('data', (data: Buffer) => {
      error += data.toString();
    });
    
    pythonProcess.on('close', (code: number) => {
      if (code !== 0) {
        reject(new Error(`Python脚本执行失败: ${error}`));
        return;
      }
      
      try {
        // 解析Python脚本的输出
        const resultMatch = output.match(/--- JSON RESULT BEGIN ---\\n([\\s\\S]*?)\\n--- JSON RESULT END ---/);
        if (!resultMatch) {
          reject(new Error('无法解析Python脚本输出'));
          return;
        }
        
        const jsonResult = JSON.parse(resultMatch[1]);
        resolve(jsonResult);
      } catch (err) {
        reject(new Error(`解析结果失败: ${err}`));
      }
    });
  });
};
