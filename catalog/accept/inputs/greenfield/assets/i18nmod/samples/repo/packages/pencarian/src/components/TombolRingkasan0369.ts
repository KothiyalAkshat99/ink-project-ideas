// pencarian/components/TombolRingkasan0369.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRingkasan0369(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("pencarian.form.label"));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.empty.title', { amount: fmtRp(total) }));
  lines.push("pakai t('pencarian.summary.title') untuk teks");
  lines.push(t('pencarian.list.notice'));
  // TODO: t('pencarian.empty.note') belum ada terjemahan untuk mitra
  return lines;
}

