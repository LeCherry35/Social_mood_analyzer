import { useState, useEffect } from 'react';
import { getAnalytics, getRequestInfo } from '../services/api';
import { Row, Col, Alert } from 'antd';
import { WarningOutlined, ExclamationCircleOutlined } from '@ant-design/icons';
import HeaderCard from '../components/dashboard/HeaderCard';
import FiltersCard from '../components/dashboard/FiltersCard';
import AggregateMetrics from '../components/dashboard/AggregateMetrics';
import GeographicDistribution from '../components/dashboard/GeographicDistribution';
import LanguageDistribution from '../components/dashboard/LanguageDistribution';
import StanceDistribution from '../components/dashboard/StanceDistribution';
import CommunicationStyle from '../components/dashboard/CommunicationStyle';
import VADScores from '../components/dashboard/VADScores';
import CompetitorMentions from '../components/dashboard/CompetitorMentions';
import ChurnReasons from '../components/dashboard/ChurnReasons';
import ThreadAnalysis from '../components/dashboard/ThreadAnalysis';

function Dashboard() {
  const [analyticsData, setAnalyticsData] = useState([]);
  const [requestInfo, setRequestInfo] = useState(null);
  const [error, setError] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(7);
  const [searchDominantTopic, setSearchDominantTopic] = useState('');
  const [filterTrustLevel, setFilterTrustLevel] = useState(null);
  const [filterSentiment, setFilterSentiment] = useState(null);

  // Fetch request info once on component mount
  useEffect(() => {
    const fetchRequestInfo = async () => {
      try {
        const requestInfoResponse = await getRequestInfo().catch(() => null);
        setRequestInfo(requestInfoResponse);
      } catch (err) {
        console.error('Failed to fetch request info:', err);
      }
    };

    fetchRequestInfo();
  }, []);

  // Fetch analytics data continuously (data comes in portions)
  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        setError(null);
        const analyticsResponse = await getAnalytics();
        setAnalyticsData(Array.isArray(analyticsResponse) ? analyticsResponse : analyticsResponse.data || []);
      } catch (err) {
        console.error('Failed to fetch analytics:', err);
        setError(err.message || 'Failed to load analytics data');
        setAnalyticsData([]);
      }
    };

    // Initial fetch
    fetchAnalytics();

    // Set up polling - fetch every 5 seconds continuously (data comes in portions)
    const pollInterval = setInterval(() => {
      if (!error) {
        fetchAnalytics();
      }
    }, 5000);

    // Cleanup interval on unmount
    return () => clearInterval(pollInterval);
  }, [error]);

  // Handle error state
  if (error) {
    return (
      <div style={{ padding: '20px' }}>
        <Alert
          message="Error Loading Analytics"
          description={error}
          type="error"
          showIcon
          icon={<ExclamationCircleOutlined />}
        />
      </div>
    );
  }

  if (analyticsData.length === 0) {
    return (
      <div style={{ padding: '20px' }}>
        <Alert
          message="No Data Available Yet"
          description="Your survey is processing in the background. Analytics data will appear here once the analysis is complete."
          type="info"
          showIcon
        />
      </div>
    );
  }

  const mockAnalyticsData = analyticsData;

  // Filter data based on user selections
  const filteredData = mockAnalyticsData.filter(thread => {
    const matchesTopic = !searchDominantTopic ||
      thread.dominant_topic.toLowerCase().includes(searchDominantTopic.toLowerCase());
    const matchesTrust = filterTrustLevel === null ||
      (filterTrustLevel === 'high' && thread.trust_level > 0.6) ||
      (filterTrustLevel === 'medium' && thread.trust_level >= 0.4 && thread.trust_level <= 0.6) ||
      (filterTrustLevel === 'low' && thread.trust_level < 0.4);
    const matchesSentiment = filterSentiment === null ||
      (filterSentiment === 'positive' && thread.mood.positive > thread.mood.negative) ||
      (filterSentiment === 'negative' && thread.mood.negative > thread.mood.positive) ||
      (filterSentiment === 'neutral' && thread.mood.neutral > Math.max(thread.mood.positive, thread.mood.negative));

    return matchesTopic && matchesTrust && matchesSentiment;
  });

  // Pagination
  const totalThreads = filteredData.length;
  const startIdx = (currentPage - 1) * pageSize;
  const paginatedData = filteredData.slice(startIdx, startIdx + pageSize);

  // For aggregations, use ALL data (not just paginated) to show overall insights
  const mockAnalyticsDataForAggregation = mockAnalyticsData;

  const avgTrustLevel = mockAnalyticsDataForAggregation.length > 0
    ? mockAnalyticsDataForAggregation.reduce((sum, item) => sum + item.trust_level, 0) / mockAnalyticsDataForAggregation.length
    : 0;

  // Aggregate all topics across threads (use all data for true distribution)
  const allTopics = {};
  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      if (!allTopics[topic.topic]) {
        allTopics[topic.topic] = { count: 0, totalWeight: 0, avgIntensity: 0, intensityCount: 0 };
      }
      allTopics[topic.topic].count++;
      allTopics[topic.topic].totalWeight += topic.weight;

      topic?.emotions?.forEach(emotion => {
        allTopics[topic.topic].avgIntensity += emotion.intensity;
        allTopics[topic.topic].intensityCount++;
      });
    });
  });

  // Prepare mood data for paginated threads - will display with bottom pagination
  const moodTrendData = paginatedData.map((item, index) => ({
    id: item.id,
    thread: `#${startIdx + index + 1}`,
    dominant_topic: item.dominant_topic.replace(/_/g, ' '),
    positive: parseFloat((item.mood.positive * 100).toFixed(1)),
    neutral: parseFloat((item.mood.neutral * 100).toFixed(1)),
    negative: parseFloat((item.mood.negative * 100).toFixed(1)),
    trust: parseFloat((item.trust_level * 100).toFixed(1))
  }));

  // Aggregate countries across all threads
  const aggregatedCountries = {};
  mockAnalyticsData.forEach(thread => {
    Object.entries(thread?.countries || {}).forEach(([country, value]) => {
      if (!aggregatedCountries[country]) aggregatedCountries[country] = 0;
      aggregatedCountries[country] += value;
    });
  });
  const allCountriesData = Object.entries(aggregatedCountries)
    .map(([key, value]) => ({
      name: key.toUpperCase(),
      value: parseFloat(((value / totalThreads) * 100).toFixed(1))
    }))
    .sort((a, b) => b.value - a.value);

  // Group countries: show top 5, group rest as "Others"
  const countryDataForChart = (() => {
    const top5 = allCountriesData.slice(0, 5);
    const others = allCountriesData.slice(5);
    const othersSum = others.reduce((sum, item) => sum + item.value, 0);
    return othersSum > 0 ? [...top5, { name: 'Others', value: parseFloat(othersSum.toFixed(1)) }] : top5;
  })();

  // Aggregate languages across all threads
  const aggregatedLanguages = {};
  mockAnalyticsData.forEach(thread => {
    Object.entries(thread?.languages || {}).forEach(([lang, value]) => {
      if (!aggregatedLanguages[lang]) aggregatedLanguages[lang] = 0;
      aggregatedLanguages[lang] += value;
    });
  });
  const allLanguagesData = Object.entries(aggregatedLanguages)
    .map(([key, value]) => ({
      name: key.toUpperCase(),
      value: parseFloat(((value / totalThreads) * 100).toFixed(1))
    }))
    .sort((a, b) => b.value - a.value);

  // Group languages: show top 5, group rest as "Others"
  const languageDataForChart = (() => {
    const top5 = allLanguagesData.slice(0, 5);
    const others = allLanguagesData.slice(5);
    const othersSum = others.reduce((sum, item) => sum + item.value, 0);
    return othersSum > 0 ? [...top5, { name: 'Others', value: parseFloat(othersSum.toFixed(1)) }] : top5;
  })();

  // Aggregate stance distribution across all topics (use all data)
  const aggregatedStance = { support: 0, oppose: 0, neutral: 0, indifferent: 0 };
  let stanceCount = 0;
  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      aggregatedStance.support += topic?.stance_distribution?.support || 0;
      aggregatedStance.oppose += topic?.stance_distribution?.oppose || 0;
      aggregatedStance.neutral += topic?.stance_distribution?.neutral || 0;
      aggregatedStance.indifferent += topic?.stance_distribution?.indifferent || 0;
      stanceCount++;
    });
  });
  const stanceData = [
    {
      category: 'Overall',
      support: parseFloat((aggregatedStance.support / stanceCount * 100).toFixed(1)),
      oppose: parseFloat((aggregatedStance.oppose / stanceCount * 100).toFixed(1)),
      neutral: parseFloat((aggregatedStance.neutral / stanceCount * 100).toFixed(1)),
      indifferent: parseFloat((aggregatedStance.indifferent / stanceCount * 100).toFixed(1))
    }
  ];

  // Aggregate communication styles across all topics (use all data)
  const aggregatedCommunicationStyle = { aggressive: 0, ironic: 0, constructive: 0, passive: 0, positive: 0 };
  let communicationCount = 0;
  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      aggregatedCommunicationStyle.aggressive += topic?.communication_style?.aggressive || 0;
      aggregatedCommunicationStyle.ironic += topic?.communication_style?.ironic || 0;
      aggregatedCommunicationStyle.constructive += topic?.communication_style?.constructive || 0;
      aggregatedCommunicationStyle.passive += topic?.communication_style?.passive || 0;
      aggregatedCommunicationStyle.positive += topic?.communication_style?.positive || 0;
      communicationCount++;
    });
  });
  const communicationStyleData = [
    {
      name: 'Aggressive',
      value: parseFloat((aggregatedCommunicationStyle.aggressive / communicationCount * 100).toFixed(1))
    },
    {
      name: 'Ironic',
      value: parseFloat((aggregatedCommunicationStyle.ironic / communicationCount * 100).toFixed(1))
    },
    {
      name: 'Constructive',
      value: parseFloat((aggregatedCommunicationStyle.constructive / communicationCount * 100).toFixed(1))
    },
    {
      name: 'Passive',
      value: parseFloat((aggregatedCommunicationStyle.passive / communicationCount * 100).toFixed(1))
    },
    {
      name: 'Positive',
      value: parseFloat((aggregatedCommunicationStyle.positive / communicationCount * 100).toFixed(1))
    }
  ];

  // Aggregate VAD (Valence, Arousal, Dominance) scores (use all data)
  const aggregatedVAD = { valence: 0, arousal: 0, dominance: 0 };
  let vadCount = 0;
  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      aggregatedVAD.valence += topic?.vad?.valence || 0;
      aggregatedVAD.arousal += topic?.vad?.arousal || 0;
      aggregatedVAD.dominance += topic?.vad?.dominance || 0;
      vadCount++;
    });
  });
  const vadData = [
    {
      dimension: 'Valence',
      score: parseFloat((aggregatedVAD.valence / vadCount * 100).toFixed(1))
    },
    {
      dimension: 'Arousal',
      score: parseFloat((aggregatedVAD.arousal / vadCount * 100).toFixed(1))
    },
    {
      dimension: 'Dominance',
      score: parseFloat((aggregatedVAD.dominance / vadCount * 100).toFixed(1))
    }
  ];

  // Aggregate competitor mentions (use all data)
  const competitorMentions = {};
  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      topic?.competitor_mentions?.forEach(competitor => {
        if (!competitorMentions[competitor.name]) {
          competitorMentions[competitor.name] = { share: 0, sentiments: {} };
        }
        competitorMentions[competitor.name].share += competitor.share;
        competitorMentions[competitor.name].sentiments[competitor.sentiment] = (competitorMentions[competitor.name].sentiments[competitor.sentiment] || 0) + 1;
      });
    });
  });
  const competitorData = Object.entries(competitorMentions)
    .map(([name, data]) => ({
      name,
      share: parseFloat((data.share * 100).toFixed(1))
    }))
    .sort((a, b) => b.share - a.share);

  // Calculate switching intent and competitive disadvantages (use all data)
  let totalSwitchingIntent = 0;
  let switchingIntentCount = 0;
  let competitiveDisadvantageThreads = 0;
  const allChurnReasons = {};

  mockAnalyticsDataForAggregation.forEach(thread => {
    thread?.topics?.forEach(topic => {
      if (topic?.switching_intent > 0) {
        totalSwitchingIntent += topic.switching_intent;
        switchingIntentCount++;
      }
      if (topic?.competitive_disadvantage_detected) {
        competitiveDisadvantageThreads++;
        topic?.churn_reasons?.forEach(reason => {
          allChurnReasons[reason] = (allChurnReasons[reason] || 0) + 1;
        });
      }
    });
  });
  const avgSwitchingIntent = switchingIntentCount > 0 ? totalSwitchingIntent / switchingIntentCount : 0;
  const churnReasonsData = Object.entries(allChurnReasons)
    .map(([reason, count]) => ({
      reason: reason.replace(/_/g, ' '),
      count
    }))
    .sort((a, b) => b.count - a.count);

  return (
    <div style={{ padding: '0 0 40px 0' }}>
      <HeaderCard
        requestInfo={requestInfo}
        totalThreads={totalThreads}
        topicsCount={Object.keys(allTopics).length}
      />

      {competitiveDisadvantageThreads > 0 && (
        <Alert
          message="⚠️ Competitive Disadvantage Detected"
          description={`${competitiveDisadvantageThreads} topic(s) show competitive disadvantage with ${switchingIntentCount} mentions of switching intent. See churn analysis below.`}
          type="warning"
          showIcon
          icon={<WarningOutlined />}
          style={{ marginBottom: '20px' }}
          closable
        />
      )}

      <FiltersCard
        searchDominantTopic={searchDominantTopic}
        setSearchDominantTopic={setSearchDominantTopic}
        filterTrustLevel={filterTrustLevel}
        setFilterTrustLevel={setFilterTrustLevel}
        filterSentiment={filterSentiment}
        setFilterSentiment={setFilterSentiment}
        setCurrentPage={setCurrentPage}
        paginatedDataLength={paginatedData.length}
        totalThreads={totalThreads}
        totalAnalytics={mockAnalyticsDataForAggregation.length}
      />

      <AggregateMetrics
        avgTrustLevel={avgTrustLevel}
        totalThreads={totalThreads}
        topicsCount={Object.keys(allTopics).length}
        avgSwitchingIntent={avgSwitchingIntent}
      />

      <Row gutter={[16, 16]} style={{ marginBottom: '30px' }}>
        <Col xs={24} sm={12}>
          <GeographicDistribution
            countryDataForChart={countryDataForChart}
            allCountriesData={allCountriesData}
          />
        </Col>

        <Col xs={24} sm={12}>
          <LanguageDistribution
            languageDataForChart={languageDataForChart}
            allLanguagesData={allLanguagesData}
          />
        </Col>

        <Col xs={24} sm={12}>
          <StanceDistribution stanceData={stanceData} />
        </Col>

        <Col xs={24} sm={12}>
          <CommunicationStyle communicationStyleData={communicationStyleData} />
        </Col>

        <Col xs={24} sm={12}>
          <VADScores vadData={vadData} />
        </Col>

        {competitorData.length > 0 && (
          <Col xs={24} sm={12}>
            <CompetitorMentions competitorData={competitorData} />
          </Col>
        )}

        {churnReasonsData.length > 0 && (
          <Col xs={24} sm={12}>
            <ChurnReasons churnReasonsData={churnReasonsData} />
          </Col>
        )}
      </Row>

      <ThreadAnalysis
        currentPage={currentPage}
        setCurrentPage={setCurrentPage}
        totalThreads={totalThreads}
        pageSize={pageSize}
        setPageSize={setPageSize}
        moodTrendData={moodTrendData}
        paginatedData={paginatedData}
        startIdx={startIdx}
      />
    </div>
  );
}

export default Dashboard;
