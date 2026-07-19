# 员工调入部门示例

这个目录实现了 Semantic Delivery Kit README 中的完整证明链：从一条用户陈述开始，发布经过人工确认的业务本体，冻结一个原子 AC，通过 TDD 实现真实生产代码，提交结构化证据，最后由 Verify 独立裁决。

本目录是自包含的教学示例。`user` 确认记录表示示例流程中的显式人工门禁，不应复制到真实项目中冒充实际确认。

## 证明链

```text
source/requirement.md
  -> ontology/proposal.yaml
  -> source/ontology-confirmation.yaml
  -> ontology/organization/releases/1.0.0.yaml
  -> verify/baseline-v1.yaml
  -> source/baseline-confirmation.yaml
  -> tdd/request.yaml
  -> implementation/organization/
  -> tdd/ac-test-trace.yaml
  -> evidence/EVD-TDD-001.yaml
  -> verify/verification.yaml
```

## 关键结论

- 本体只定义 `Employee`、`Department` 和 `Employee.belongsToDepartment`，不定义调动 Action。
- `actions.TransferEmployee` 只属于 `BASELINE-001@1`。
- `dev-ac-tdd` 一次只实现 `AC-001`，测试通过不自动产生 PASS。
- `dev-verify` 读取测试、断言与生产代码引用后，才在本示例的 Service 行为范围内裁决为 PASS。
- HTTP API、数据库适配器和并发调动不在本示例的已验证范围内。

## 运行验证

在仓库根目录执行本体校验：

```bash
python3 business-ontology/scripts/validate_ontology.py \
  examples/employee-transfer/ontology
```

运行聚焦测试和完整 Go 测试：

```bash
cd examples/employee-transfer/implementation
go test -v ./organization -run '^TestTransferEmployeeChangesDepartment$'
go test ./...
```

## 目录说明

| 路径 | 含义 |
|---|---|
| `source/` | 原始需求与两个人工确认门禁 |
| `ontology/` | 本体候选、发布结果和不可变发布版本 |
| `verify/baseline-v1.yaml` | REQ、AC、本体切片和冻结基线 |
| `tdd/request.yaml` | `dev-ac-tdd` 的准入输入 |
| `implementation/` | 可运行的 Go 生产代码与行为测试 |
| `tdd/ac-test-trace.yaml` | AC 与测试、代码的追溯关系 |
| `evidence/` | 最终测试结果和结构化证据包 |
| `verify/verification.yaml` | AC 与 REQ 的最终裁决 |
