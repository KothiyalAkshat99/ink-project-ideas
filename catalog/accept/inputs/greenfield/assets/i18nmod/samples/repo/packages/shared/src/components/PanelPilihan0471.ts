// shared/components/PanelPilihan0471.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelPilihan0471(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("shared.header.hint"));
  lines.push(t('shared.list.hint'));
  lines.push("pakai t('shared.dialog.subtitle') untuk teks");
  lines.push(t('shared.detail.subtitle'));
  return lines;
}

