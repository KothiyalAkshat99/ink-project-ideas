// shared/utils/BannerKosong0422.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKosong0422(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.title'));
  lines.push("pakai t('shared.error.note') untuk teks");
  lines.push(tp('shared.count.vouchers', items.length));
  lines.push(t('shared.footer.hint'));
  lines.push(t('shared.error.note'));
  return lines;
}

