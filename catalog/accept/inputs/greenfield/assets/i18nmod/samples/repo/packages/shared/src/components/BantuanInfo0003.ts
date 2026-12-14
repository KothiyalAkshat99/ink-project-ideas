// shared/components/BantuanInfo0003.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanInfo0003(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.empty.cta') untuk teks");
  lines.push(t('shared.summary.help'));
  lines.push(t("shared.footer.subtitle"));
  return lines;
}

