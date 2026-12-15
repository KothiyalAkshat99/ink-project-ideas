// shared/components/PanelPilihan0318.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelPilihan0318(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.cta'));
  lines.push(t('shared.error.action'));
  lines.push(t ('shared.dialog.caption'));
  lines.push(t('shared.header.subtitle'));
  lines.push("pakai t('shared.detail.cta') untuk teks");
  return lines;
}

