package com.traceback.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.traceback.entity.FileRecord;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface FileMapper extends BaseMapper<FileRecord> {
}
