import { Card, Row, Col, Input, Select, Button, Typography } from 'antd';

function FiltersCard({
  searchDominantTopic,
  setSearchDominantTopic,
  filterTrustLevel,
  setFilterTrustLevel,
  filterSentiment,
  setFilterSentiment,
  setCurrentPage,
  paginatedDataLength,
  totalThreads,
  totalAnalytics
}) {
  const handleClearFilters = () => {
    setSearchDominantTopic('');
    setFilterTrustLevel(null);
    setFilterSentiment(null);
    setCurrentPage(1);
  };

  return (
    <Card style={{ marginBottom: '20px', background: '#fafafa' }}>
      <Typography.Title level={5} style={{ marginTop: 0 }}>
        Filters & Search
      </Typography.Title>
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Input
            placeholder="Search by dominant topic..."
            value={searchDominantTopic}
            onChange={(e) => {
              setSearchDominantTopic(e.target.value);
              setCurrentPage(1);
            }}
          />
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Select
            placeholder="Filter by trust level"
            value={filterTrustLevel}
            onChange={(val) => {
              setFilterTrustLevel(val);
              setCurrentPage(1);
            }}
            allowClear
          >
            <Select.Option value="high">High (&gt;60%)</Select.Option>
            <Select.Option value="medium">Medium (40-60%)</Select.Option>
            <Select.Option value="low">Low (&lt;40%)</Select.Option>
          </Select>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Select
            placeholder="Filter by sentiment"
            value={filterSentiment}
            onChange={(val) => {
              setFilterSentiment(val);
              setCurrentPage(1);
            }}
            allowClear
          >
            <Select.Option value="positive">Positive</Select.Option>
            <Select.Option value="negative">Negative</Select.Option>
            <Select.Option value="neutral">Neutral</Select.Option>
          </Select>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Button block onClick={handleClearFilters}>
            Clear Filters
          </Button>
        </Col>
      </Row>
      <div style={{ marginTop: '12px', color: '#666', fontSize: '0.9rem' }}>
        Showing {paginatedDataLength} of {totalThreads} threads (from {totalAnalytics} total)
      </div>
    </Card>
  );
}

export default FiltersCard;
