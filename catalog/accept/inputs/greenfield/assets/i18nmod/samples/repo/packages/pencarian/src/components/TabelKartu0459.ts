// pencarian/components/TabelKartu0459.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelKartu0459(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.banner.hint', { amount: fmtRp(total) }));
  lines.push(t("pencarian.banner.cta"));
  // TODO: t('pencarian.header.help') belum ada terjemahan untuk mitra
  lines.push("pakai t('pencarian.banner.hint') untuk teks");
  return lines;
}

