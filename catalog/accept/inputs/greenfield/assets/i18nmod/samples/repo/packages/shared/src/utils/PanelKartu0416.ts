// shared/utils/PanelKartu0416.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKartu0416(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.detail.notice'));
  // TODO: t('shared.empty.notice') belum ada terjemahan untuk mitra
  lines.push("pakai t('shared.detail.cta') untuk teks");
  lines.push(t('shared.empty.title', { amount: fmtRp(total) }));
  return lines;
}

