import { useRef, useEffect, useState } from 'react';
import * as d3 from 'd3';

const EMOTIONS_ORDER = [
  'Anger', 'Disappointment', 'Frustration', 'Fear', 'Anxiety',
  'Sadness', 'Disgust', 'Surprise', 'Anticipation', 'Hope', 'Joy', 'Trust'
];

function extractMatrixData(analyticsRecords) {
  const topicMap = {};

  for (const record of analyticsRecords) {
    if (!record.topics) continue;
    for (const topic of record.topics) {
      const key = topic.topic;
      if (!topicMap[key]) {
        topicMap[key] = {
          topic: key,
          polarization_degree: [],
          bipolar_structure: [],
          emotions: {},
        };
      }
      topicMap[key].polarization_degree.push(topic.polarization_degree);
      topicMap[key].bipolar_structure.push(topic.bipolar_structure);

      for (const em of topic.emotions) {
        if (!topicMap[key].emotions[em.emotion]) {
          topicMap[key].emotions[em.emotion] = [];
        }
        topicMap[key].emotions[em.emotion].push(em.intensity);
      }
    }
  }

  const topics = [];
  const cells = [];

  for (const [topicName, data] of Object.entries(topicMap)) {
    const avgPolarization = d3.mean(data.polarization_degree);
    const bipolarMajority = data.bipolar_structure.filter(Boolean).length > data.bipolar_structure.length / 2;

    topics.push({
      topic: topicName,
      polarization_degree: avgPolarization,
      bipolar_structure: bipolarMajority,
    });

    for (const [emotion, intensities] of Object.entries(data.emotions)) {
      cells.push({
        topic: topicName,
        emotion,
        intensity: d3.mean(intensities),
        polarization_degree: avgPolarization,
        bipolar_structure: bipolarMajority,
      });
    }
  }

  topics.sort((a, b) => b.polarization_degree - a.polarization_degree);

  const emotionsPresent = [...new Set(cells.map(c => c.emotion))];
  const orderedEmotions = EMOTIONS_ORDER.filter(e => emotionsPresent.includes(e));

  return { topics, cells, emotions: orderedEmotions };
}

function formatTopicLabel(topic) {
  return topic.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
}

export default function EmotionPolarizationMatrix({ data }) {
  const svgRef = useRef(null);
  const tooltipRef = useRef(null);
  const [dimensions, setDimensions] = useState({ width: 900, height: 500 });

  useEffect(() => {
    if (!data || data.length === 0) return;

    const { topics, cells, emotions } = extractMatrixData(data);
    if (topics.length === 0 || emotions.length === 0) return;

    const margin = { top: 40, right: 30, bottom: 140, left: 180 };
    const cellMaxSize = 44;
    const cellPadding = 4;

    const width = margin.left + margin.right + topics.length * (cellMaxSize + cellPadding);
    const height = margin.top + margin.bottom + emotions.length * (cellMaxSize + cellPadding);

    setDimensions({ width, height });

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();

    svg
      .attr('width', width)
      .attr('height', height)
      .attr('viewBox', `0 0 ${width} ${height}`);

    const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`);

    const innerWidth = topics.length * (cellMaxSize + cellPadding);
    const innerHeight = emotions.length * (cellMaxSize + cellPadding);

    const xScale = d3.scaleBand()
      .domain(topics.map(t => t.topic))
      .range([0, innerWidth])
      .padding(0.08);

    const yScale = d3.scaleBand()
      .domain(emotions)
      .range([0, innerHeight])
      .padding(0.08);

    const colorScale = d3.scaleSequential(d3.interpolateYlOrRd)
      .domain([0, 1]);

    const sizeScale = d3.scaleLinear()
      .domain([0, 1])
      .range([0.35, 1]);

    const tooltip = d3.select(tooltipRef.current);

    g.append('g')
      .attr('transform', `translate(0, ${innerHeight})`)
      .call(d3.axisBottom(xScale).tickSize(0))
      .select('.domain').remove();

    g.select('g')
      .selectAll('text')
      .text(d => formatTopicLabel(d))
      .attr('transform', 'rotate(-45)')
      .attr('text-anchor', 'end')
      .attr('dx', '-0.5em')
      .attr('dy', '0.15em')
      .style('font-size', '11px')
      .style('fill', '#e0e0e0');

    g.append('g')
      .call(d3.axisLeft(yScale).tickSize(0))
      .select('.domain').remove();

    g.selectAll('.tick text')
      .style('font-size', '12px')
      .style('fill', '#e0e0e0');

    const cellGroups = g.selectAll('.cell')
      .data(cells)
      .enter()
      .append('g')
      .attr('class', 'cell')
      .attr('transform', d => {
        const x = xScale(d.topic);
        const y = yScale(d.emotion);
        if (x === undefined || y === undefined) return 'translate(-9999,-9999)';
        return `translate(${x + xScale.bandwidth() / 2}, ${y + yScale.bandwidth() / 2})`;
      });

    cellGroups.append('rect')
      .attr('x', d => -xScale.bandwidth() * sizeScale(d.polarization_degree) / 2)
      .attr('y', d => -yScale.bandwidth() * sizeScale(d.polarization_degree) / 2)
      .attr('width', d => xScale.bandwidth() * sizeScale(d.polarization_degree))
      .attr('height', d => yScale.bandwidth() * sizeScale(d.polarization_degree))
      .attr('rx', 4)
      .attr('ry', 4)
      .attr('fill', d => colorScale(d.intensity))
      .attr('stroke', d => d.bipolar_structure ? '#fff' : 'none')
      .attr('stroke-width', d => d.bipolar_structure ? 1.5 : 0)
      .style('cursor', 'pointer')
      .on('mouseover', (event, d) => {
        tooltip
          .style('opacity', 1)
          .style('left', `${event.offsetX + 14}px`)
          .style('top', `${event.offsetY - 10}px`)
          .html(`
            <strong>${d.emotion}</strong> × <strong>${formatTopicLabel(d.topic)}</strong><br/>
            Intensity: <span style="color:${colorScale(d.intensity)}">${d.intensity.toFixed(2)}</span><br/>
            Polarization: ${d.polarization_degree.toFixed(2)}<br/>
            Bipolar: ${d.bipolar_structure ? '⚡ Yes' : 'No'}
          `);
      })
      .on('mousemove', (event) => {
        tooltip
          .style('left', `${event.offsetX + 14}px`)
          .style('top', `${event.offsetY - 10}px`);
      })
      .on('mouseout', () => {
        tooltip.style('opacity', 0);
      });

    cellGroups
      .filter(d => d.bipolar_structure)
      .append('text')
      .attr('text-anchor', 'middle')
      .attr('dominant-baseline', 'central')
      .attr('font-size', '10px')
      .attr('pointer-events', 'none')
      .text('⚡');

    const legendWidth = 200;
    const legendHeight = 10;
    const legendX = innerWidth - legendWidth;
    const legendY = -30;

    const defs = svg.append('defs');
    const linearGradient = defs.append('linearGradient').attr('id', 'intensity-gradient');
    linearGradient.append('stop').attr('offset', '0%').attr('stop-color', colorScale(0));
    linearGradient.append('stop').attr('offset', '50%').attr('stop-color', colorScale(0.5));
    linearGradient.append('stop').attr('offset', '100%').attr('stop-color', colorScale(1));

    const legend = g.append('g').attr('transform', `translate(${legendX}, ${legendY})`);

    legend.append('rect')
      .attr('width', legendWidth)
      .attr('height', legendHeight)
      .attr('rx', 3)
      .style('fill', 'url(#intensity-gradient)');

    legend.append('text')
      .attr('x', 0)
      .attr('y', -4)
      .attr('font-size', '10px')
      .attr('fill', '#aaa')
      .text('0');

    legend.append('text')
      .attr('x', legendWidth)
      .attr('y', -4)
      .attr('text-anchor', 'end')
      .attr('font-size', '10px')
      .attr('fill', '#aaa')
      .text('1');

    legend.append('text')
      .attr('x', legendWidth / 2)
      .attr('y', -4)
      .attr('text-anchor', 'middle')
      .attr('font-size', '10px')
      .attr('fill', '#ccc')
      .text('Emotion Intensity');

    const sizeLegend = g.append('g').attr('transform', `translate(${legendX - 220}, ${legendY - 5})`);

    sizeLegend.append('text')
      .attr('x', 0)
      .attr('y', 5)
      .attr('font-size', '10px')
      .attr('fill', '#ccc')
      .text('Polarization:');

    const sizeSamples = [0.2, 0.5, 0.8];
    sizeSamples.forEach((val, i) => {
      const s = 16 * sizeScale(val);
      sizeLegend.append('rect')
        .attr('x', 80 + i * 40 - s / 2)
        .attr('y', -s / 2 + 2)
        .attr('width', s)
        .attr('height', s)
        .attr('rx', 2)
        .attr('fill', '#666');

      sizeLegend.append('text')
        .attr('x', 80 + i * 40)
        .attr('y', 18)
        .attr('text-anchor', 'middle')
        .attr('font-size', '9px')
        .attr('fill', '#999')
        .text(val.toFixed(1));
    });

    sizeLegend.append('text')
      .attr('x', 80 + 3 * 40 - 10)
      .attr('y', 5)
      .attr('font-size', '10px')
      .attr('fill', '#ccc')
      .text('⚡ = bipolar');

  }, [data]);

  if (!data || data.length === 0) {
    return <div style={{ color: '#aaa', padding: '2rem' }}>No analytics data available.</div>;
  }

  return (
    <div style={{ position: 'relative', overflowX: 'auto' }}>
      <svg ref={svgRef} width={dimensions.width} height={dimensions.height} />
      <div
        ref={tooltipRef}
        style={{
          position: 'absolute',
          opacity: 0,
          background: 'rgba(20, 20, 30, 0.95)',
          border: '1px solid #555',
          borderRadius: '6px',
          padding: '8px 12px',
          fontSize: '12px',
          color: '#eee',
          pointerEvents: 'none',
          transition: 'opacity 0.15s',
          zIndex: 10,
          maxWidth: '250px',
          lineHeight: '1.5',
        }}
      />
    </div>
  );
}
